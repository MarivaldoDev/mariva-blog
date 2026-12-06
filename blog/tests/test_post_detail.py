from unittest.mock import PropertyMock, patch

from django.urls import reverse

from media.models import Image

from ..models import Post
from .test_base import TestBase


class PostDetailViewTest(TestBase):
    def test_post_detail_renders_article_and_timeline(self):
        category = self.make_category()
        post = self.make_post(
            category=category,
            content="## Primeira seção\n\nConteúdo do artigo.",
            status=Post.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse(
                "blog:post_detail",
                kwargs={
                    "category_slug": category.slug,
                    "post_slug": post.slug,
                },
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="article-page"')
        self.assertContains(response, 'id="post-content"')
        self.assertContains(response, "<h2>Primeira seção</h2>")
        self.assertContains(response, "data-timeline-list")
        self.assertContains(response, "blog/dist/post-timeline.js")

    def test_post_detail_renders_responsive_cover_and_copy_script(self):
        category = self.make_category()
        post = self.make_post(category=category, status=Post.Status.PUBLISHED)
        cover = self.make_image("cover.jpg", Image.Purpose.COVER, post)
        post.cover = cover
        post.save()

        with (
            patch.object(
                Image,
                "cover_small_url",
                new_callable=PropertyMock,
                return_value="/media/cover-480.webp",
            ),
            patch.object(
                Image,
                "cover_srcset",
                new_callable=PropertyMock,
                return_value="/media/cover-480.webp 480w, /media/cover-800.webp 800w",
            ),
        ):
            response = self.client.get(
                reverse(
                    "blog:post_detail",
                    kwargs={
                        "category_slug": category.slug,
                        "post_slug": post.slug,
                    },
                )
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'src="/media/cover-480.webp"')
        self.assertContains(response, "cover-800.webp 800w")
        self.assertContains(response, "blog/dist/post-code-copy.js")
