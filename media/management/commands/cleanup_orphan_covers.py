from pathlib import PurePosixPath

from django.core.management.base import BaseCommand

from media.models import Image


class Command(BaseCommand):
    help = "Lista ou remove imagens de capa sem posts associados."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Remove os arquivos e registros. Sem esta opção, apenas lista.",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]
        images = (
            Image.objects.filter(
                purpose=Image.Purpose.COVER,
                covering_posts__isnull=True,
            )
            .distinct()
            .order_by("pk")
        )

        if not images.exists():
            self.stdout.write("Nenhuma capa órfã encontrada.")
            return

        removed_count = 0

        for image in images.iterator():
            storage = image.image.storage
            original = image.image.name
            paths = [original] if original else []

            if original:
                parent = PurePosixPath(original).parent
                paths.extend(
                    str(parent / "variants" / f"cover-{width}.webp")
                    for width in Image.COVER_VARIANT_WIDTHS
                )

            self.stdout.write(f"Imagem {image.pk}: {original or '(sem arquivo)'}")
            for path in paths:
                exists = storage.exists(path)
                self.stdout.write(f"  {'presente' if exists else 'ausente'}: {path}")

            if not apply_changes:
                continue

            # Confere novamente para não remover uma capa que tenha sido associada.
            if Image.objects.filter(
                pk=image.pk,
                covering_posts__isnull=False,
            ).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f"  Ignorada: imagem {image.pk} agora está em uso."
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
