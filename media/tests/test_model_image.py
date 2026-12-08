from unittest.mock import patch

from blog.tests.test_base import TestBase

from ..models import Image, upload_path


class ImageModelTest(TestBase):
    def setUp(self) -> None:
        super().setUp()
        self.post = self.make_post(title="Teste")
        self.image = self.make_image("teste.jpg", Image.Purpose.CONTENT, self.post)

    def test_image_str_method(self):
        self.assertEqual(str(self.image), "Teste - content")

    def test_image_str_method_if_not_post(self):
        self.image = self.make_image("teste.jpg", Image.Purpose.CONTENT, None)
        self.assertEqual(str(self.image), f"Image {self.image.uuid}")

    def test_image_str_method_if_post_deleted(self):
        image_uuid = self.image.uuid

        self.post.delete()
        self.image.refresh_from_db()

        self.assertIsNone(self.image.post)
        self.assertEqual(str(self.image), f"Image {image_uuid}")

    def test_image_upload_path_correct(self):
        filename = "capa.JPG"
        expected = (
            f"posts/{self.post.pk}/{self.image.purpose}/{self.image.uuid}/original.jpg"
        )

        self.assertEqual(upload_path(self.image, filename), expected)

    def test_image_cover_variant_url_returns_url_when_variant_exists(self):
        storage = self.image.image.storage

        with (
            patch.object(storage, "exists", return_value=True),
            patch.object(storage, "url", return_value="/media/cover-800.webp"),
        ):
            result = self.image.cover_variant_url(800)

        self.assertEqual(result, "/media/cover-800.webp")

    def test_image_content_variant_url_returns_url_when_variant_exists(self):
        storage = self.image.image.storage

        with (
            patch.object(storage, "exists", return_value=True),
            patch.object(storage, "url", return_value="/media/zoom.webp"),
        ):
            result = self.image.content_variant_url("zoom")

        self.assertEqual(result, "/media/zoom.webp")
