import re
from datetime import timedelta
from pathlib import PurePosixPath

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from blog.models import Post
from media.models import Image

IMAGE_REFERENCE_PATTERN = re.compile(
    r"image:\s*([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
    re.IGNORECASE,
)


def get_referenced_image_uuids() -> set[str]:
    referenced_uuids = set()

    for content in Post.objects.values_list("content", flat=True).iterator():
        for match in IMAGE_REFERENCE_PATTERN.finditer(content or ""):
            referenced_uuids.add(match.group(1).lower())

    return referenced_uuids


class Command(BaseCommand):
    help = "Lista ou remove imagens de conteúdo sem referência em posts."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Remove arquivos e registros. Sem esta opção, apenas lista.",
        )
        parser.add_argument(
            "--older-than-days",
            type=int,
            default=7,
            help="Considera apenas imagens com esta idade mínima (padrão: 7 dias).",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]
        older_than_days = options["older_than_days"]
        if older_than_days < 0:
            raise CommandError("--older-than-days não pode ser negativo.")

        cutoff = timezone.now() - timedelta(days=older_than_days)
        referenced_uuids = get_referenced_image_uuids()
        images = (
            Image.objects.filter(
                purpose=Image.Purpose.CONTENT,
                created_at__lt=cutoff,
            )
            .exclude(uuid__in=referenced_uuids)
            .order_by("pk")
        )

        if not images.exists():
            self.stdout.write(
                f"Nenhuma imagem de conteúdo órfã há pelo menos {older_than_days} dias."
            )
            return

        removed_count = 0

        for image in images.iterator():
            original = image.image.name
            paths = [original] if original else []

            if original:
                variants_dir = PurePosixPath(original).parent / "variants"
                paths.extend(
                    str(variants_dir / f"{variant}.webp")
                    for variant in ("processed", "zoom")
                )

            storage = image.image.storage
            self.stdout.write(f"Imagem {image.pk}: {original or '(sem arquivo)'}")
            for path in paths:
                exists = storage.exists(path)
                self.stdout.write(f"  {'presente' if exists else 'ausente'}: {path}")

            if not apply_changes:
                continue

            # Recheck usage and age immediately before deleting storage objects.
            if (
                str(image.uuid).lower() in get_referenced_image_uuids()
                or not Image.objects.filter(
                    pk=image.pk,
                    purpose=Image.Purpose.CONTENT,
                    created_at__lt=cutoff,
                ).exists()
            ):
                self.stdout.write(
                    self.style.WARNING(
                        f"  Ignorada: imagem {image.pk} está em uso ou é recente."
                    )
                )
                continue

            for path in paths:
                if storage.exists(path):
                    storage.delete(path)

            image.delete()
            removed_count += 1

        if apply_changes:
            self.stdout.write(
                self.style.SUCCESS(f"Registros removidos: {removed_count}")
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    "Simulação: nada foi removido. Use --apply para excluir."
                )
            )
