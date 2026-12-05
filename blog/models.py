from autoslug import AutoSlugField
from django.core.signing import TimestampSigner
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = AutoSlugField(
        populate_from="name",
        unique=True,
        max_length=150,
        always_update=True,
    )  # type: ignore

    def __str__(self):
        return self.name


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    slug = AutoSlugField(
        populate_from="title",
        unique=True,
        max_length=250,
        always_update=True,
    )  # type: ignore
    content = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="posts"
    )
    cover = models.ForeignKey(
        "media.Image",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="covering_posts",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "blog:post_detail",
            kwargs={"category_slug": self.category.slug, "post_slug": self.slug},
        )

    def get_preview_url(self):
        signer = TimestampSigner(salt="preview-draft")
        token = signer.sign(str(self.pk))
        return f"{self.get_absolute_url()}?preview={token}"
