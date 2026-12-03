from pathlib import Path
from uuid import uuid4

from django.db import models


def upload_path(instance, filename):
    extension = Path(filename).suffix.lower()
    owner = instance.post.slug

    return f"posts/{owner}/{instance.uuid}/original{extension}"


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
        return self.purpose
