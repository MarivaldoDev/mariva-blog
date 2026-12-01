from autoslug import AutoSlugField
from django.db import models, transaction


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
    content = models.TextField()
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="posts"
    )
    image = models.ImageField(upload_to="posts/cover/%Y/%m/", null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        old_image = None
        if self.pk:
            try:
                old_post = Post.objects.only("image").get(pk=self.pk)
                if old_post.image and old_post.image != self.image:
                    old_image = old_post.image
            except Post.DoesNotExist:
                pass

        super().save(*args, **kwargs)

        if old_image:
            transaction.on_commit(lambda: old_image.delete(save=False))

    def delete(self, *args, **kwargs):
        image_to_delete = self.image
        result = super().delete(*args, **kwargs)

        if image_to_delete:
            transaction.on_commit(lambda: image_to_delete.delete(save=False))

        return result
