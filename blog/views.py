from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.db.models import Count, Q
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Category, Post


def home(request: HttpRequest) -> HttpResponse:
    last_posts = (
        Post.objects.select_related("category")
        .filter(status="published")
        .order_by("-created_at")[:12]
    )
    categories = (
        Category.objects.annotate(
            post_count=Count(
                "posts",
                filter=Q(posts__status=Post.Status.PUBLISHED),
            )
        )
        .filter(post_count__gt=0)
        .order_by("name")
    )

    return render(
        request,
        "home.html",
        {"last_posts": last_posts, "categories": categories},
    )


def post_detail(
    request: HttpRequest, category_slug: str, post_slug: str
) -> HttpResponse:
    post = get_object_or_404(
        Post.objects.select_related("category"),
        slug=post_slug,
        category__slug=category_slug,
    )

    if post.status == "draft":
        token = request.GET.get("preview")
        if not token:
            raise Http404("Post não encontrado.")

        signer = TimestampSigner(salt="preview-draft")
        try:
            post_id_assinado = signer.unsign(token, max_age=3600)
            if str(post.pk) != post_id_assinado:
                raise Http404("Link inválido.")
        except (SignatureExpired, BadSignature) as exc:
            raise Http404("Link de visualização expirado ou inválido.") from exc

    return render(request, "post_detail.html", {"post": post})
