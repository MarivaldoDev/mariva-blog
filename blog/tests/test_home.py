from unittest.mock import PropertyMock, patch

from django.urls import reverse

from media.models import Image

from ..models import Post
from .test_base import TestBase


class HomeViewTest(TestBase):
    def test_home_filters_published_posts_by_query_and_category(self):
        django_category = self.make_category("Django")
        python_category = self.make_category("Python")
        self.make_post(
            title="Django em produção",
            category=django_category,
            status=Post.Status.PUBLISHED,
        )
        self.make_post(
            title="Automação com Python",
            category=python_category,
            status=Post.Status.PUBLISHED,
        )
        self.make_post(
            title="Rascunho Django",
            category=django_category,
            status=Post.Status.DRAFT,
        )

        response = self.client.get(
            reverse("blog:home"),
            {"q": "Django", "category": django_category.slug},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django em produção")
        self.assertNotContains(response, "Automação com Python")
        self.assertNotContains(response, "Rascunho Django")
        self.assertEqual(response.context["page_obj"].paginator.count, 1)

    def test_home_renders_cover_and_markdown_excerpt(self):
        category = self.make_category()
        post = self.make_post(
            category=category,
            content="## Introdução\n\n**Resumo** do artigo para a página inicial.",
            status=Post.Status.PUBLISHED,
        )
        cover = self.make_image("cover.jpg", Image.Purpose.COVER, post)
        post.cover = cover
        post.save()

        with patch.object(
            Image,
            "cover_small_url",
            new_callable=PropertyMock,
            return_value="/media/cover-480.webp",
        ):
            response = self.client.get(reverse("blog:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'src="/media/cover-480.webp"')
        self.assertContains(response, "Resumo do artigo para a página inicial.")
        self.assertContains(response, "home-post-grid")

    def test_home_htmx_search_returns_only_results_fragment(self):
        category = self.make_category("Django")
        self.make_post(
            title="Django em produção",
            category=category,
            status=Post.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("blog:home"),
            {"q": "Django"},
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home/_post-results.html")
        self.assertContains(response, "Django em produção")
        self.assertNotContains(response, "<html")
