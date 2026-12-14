from datetime import timedelta
from io import StringIO
from pathlib import PurePosixPath
from unittest.mock import patch

from django.core.management import call_command
from django.utils import timezone

from blog.tests.test_base import TestBase
from media.models import Image


class CleanupOrphanContentImagesCommandTest(TestBase):
    def make_content_image(self):
        post = self.make_post()
        image = Image.objects.create(
            image=f"posts/{post.pk}/content/test/original.png",
            purpose=Image.Purpose.CONTENT,
            post=post,
        )
        Image.objects.filter(pk=image.pk).update(
            created_at=timezone.now() - timedelta(days=8)
        )
        image.refresh_from_db()
        return image

    def test_dry_run_lists_orphan_without_deleting_it(self):
        image = self.make_content_image()
        output = StringIO()
        storage = image.image.storage

        with (
            patch.object(storage, "exists", return_value=True),
            patch.object(storage, "delete") as delete,
        ):
            call_command("cleanup_orphan_content_images", stdout=output)

        self.assertIn(image.image.name, output.getvalue())
        self.assertIn("Simulação", output.getvalue())
        delete.assert_not_called()
        self.assertTrue(Image.objects.filter(pk=image.pk).exists())

    def test_preserves_image_referenced_by_any_post(self):
        image = self.make_content_image()
        self.make_post(content=f"![Alt](image:{image.uuid})")
        output = StringIO()
        storage = image.image.storage

        with (
            patch.object(storage, "exists") as exists,
            patch.object(storage, "delete") as delete,
        ):
            call_command("cleanup_orphan_content_images", stdout=output)

        exists.assert_not_called()
        delete.assert_not_called()
        self.assertTrue(Image.objects.filter(pk=image.pk).exists())
        self.assertIn("Nenhuma imagem de conteúdo órfã", output.getvalue())

    def test_apply_deletes_original_variants_and_record(self):
        image = self.make_content_image()
        output = StringIO()
        storage = image.image.storage
        original = image.image.name
        variants_dir = PurePosixPath(original).parent / "variants"
        expected_paths = {
            original,
            str(variants_dir / "processed.webp"),
            str(variants_dir / "zoom.webp"),
        }

        with (
            patch.object(storage, "exists", return_value=True),
            patch.object(storage, "delete") as delete,
        ):
            call_command("cleanup_orphan_content_images", "--apply", stdout=output)

        self.assertEqual(
            {call.args[0] for call in delete.call_args_list},
            expected_paths,
        )
        self.assertFalse(Image.objects.filter(pk=image.pk).exists())
        self.assertIn("Registros removidos: 1", output.getvalue())

    def test_dry_run_ignores_recent_images(self):
        image = self.make_content_image()
        Image.objects.filter(pk=image.pk).update(created_at=timezone.now())
        output = StringIO()
        storage = image.image.storage

        with (
            patch.object(storage, "exists") as exists,
            patch.object(storage, "delete") as delete,
        ):
            call_command("cleanup_orphan_content_images", stdout=output)

        exists.assert_not_called()
        delete.assert_not_called()
        self.assertTrue(Image.objects.filter(pk=image.pk).exists())
        self.assertIn("Nenhuma imagem de conteúdo órfã", output.getvalue())
