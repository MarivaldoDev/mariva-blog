from django.core.paginator import Paginator
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.db.models import Count, Q
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Category, Post


def home(request: HttpRequest) -> HttpResponse:
    search_query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    categories = list(
        Category.objects.annotate(
            post_count=Count(
                "posts",
                filter=Q(posts__status=Post.Status.PUBLISHED),
            )
        )
        .filter(post_count__gt=0)
        .order_by("name")
    )
    if category_slug not in {category.slug for category in categories}:
        category_slug = ""

    posts = Post.objects.select_related("category", "cover").filter(
        status=Post.Status.PUBLISHED
    )
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) | Q(category__name__icontains=search_query)
        )
    if category_slug:
        posts = posts.filter(category__slug=category_slug)

    paginator = Paginator(posts.order_by("-created_at", "-pk"), 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "posts": page_obj.object_list,
        "page_obj": page_obj,
        "categories": categories,
        "search_query": search_query,
        "selected_category": category_slug,
    }
    if request.headers.get("HX-Request"):
        return render(request, "home/_post-results.html", context)

    return render(request, "home.html", context)


def post_detail(
    request: HttpRequest, category_slug: str, post_slug: str
) -> HttpResponse:
    post = get_object_or_404(
        Post.objects.select_related("category", "cover"),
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

    cover = post.cover
    cover_url = cover.cover_small_url if cover and cover.image else None
    cover_srcset = cover.cover_srcset if cover and cover_url else ""

    return render(
        request,
        "post_detail.html",
        {"post": post, "cover_url": cover_url, "cover_srcset": cover_srcset},
    )
