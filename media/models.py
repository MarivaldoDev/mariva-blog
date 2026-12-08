from pathlib import Path, PurePosixPath
from uuid import uuid4

from django.db import models


def upload_path(instance, filename):
    extension = Path(filename).suffix.lower()
    return (
        f"posts/{instance.post_id}/{instance.purpose}/"
        f"{instance.uuid}/original{extension}"
    )


class Image(models.Model):
    class Purpose(models.TextChoices):
        COVER = "cover", "Cover"
        CONTENT = "content", "Content"

    uuid = models.UUIDField(
        default=uuid4,
        unique=True,
        editable=False,
    )

    image = models.ImageField(
        upload_to=upload_path,
    )

    purpose = models.CharField(
        max_length=10,
        choices=Purpose.choices,
    )

    post = models.ForeignKey(
        "blog.Post",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="images",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return (
            f"{self.post.title} - {self.purpose}" if self.post else f"Image {self.uuid}"
        )

    COVER_VARIANT_WIDTHS = (480, 800, 1200)

    def cover_variant_url(self, width: int) -> str | None:
        if not self.image or width not in self.COVER_VARIANT_WIDTHS:
            return None

        image_path = PurePosixPath(self.image.name)
        name = str(image_path.parent / "variants" / f"cover-{width}.webp")
        storage = self.image.storage

        if not storage.exists(name):
            return None

        return storage.url(name)

    @property
    def cover_small_url(self) -> str | None:
        if not self.image:
            return None
        return self.cover_variant_url(480) or self.image.url

    @property
    def cover_srcset(self) -> str:
        entries = []

        for width in self.COVER_VARIANT_WIDTHS:
            url = self.cover_variant_url(width)
            if url:
                entries.append(f"{url} {width}w")

        return ", ".join(entries)

    def content_variant_url(self, kind: str) -> str | None:
        if (
            not self.image
            or self.purpose != self.Purpose.CONTENT
            or kind not in {"processed", "zoom"}
        ):
            return None

        image_path = PurePosixPath(self.image.name)
        name = str(image_path.parent / "variants" / f"{kind}.webp")
        storage = self.image.storage

        if not storage.exists(name):
            return None

        return storage.url(name)
