from pathlib import PurePosixPath

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from PIL import Image, UnidentifiedImageError

from blog.models import Category, Post
from blog.services.images import process_content_variants, process_cover_variants
from blog.templatetags.markdown_filters import render_markdown
from media.forms import ImageForm
from media.models import Image as MyImage

from ..forms.post_forms import PostForm


@staff_member_required
def index(request):
    search_query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "all")
    if status not in {"all", Post.Status.PUBLISHED, Post.Status.DRAFT}:
        status = "all"
    posts = Post.objects.select_related("category").order_by("-created_at")

    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) | Q(category__name__icontains=search_query)
        )

    if status == "published":
        posts = posts.filter(status=Post.Status.PUBLISHED)
    elif status == "draft":
        posts = posts.filter(status=Post.Status.DRAFT)

    paginator = Paginator(posts, 6)
    page_obj = paginator.get_page(request.GET.get("page"))
    post_counts = Post.objects.aggregate(
        total=Count("pk"),
        published=Count("pk", filter=Q(status=Post.Status.PUBLISHED)),
    )

    context = {
        "posts": page_obj.object_list,
        "post_count": post_counts["total"],
        "published_post_count": post_counts["published"],
        "category_count": Category.objects.count(),
        "search_query": search_query,
        "displayed_post_count": page_obj.paginator.count,
        "page_obj": page_obj,
        "status": status,
    }

    if request.headers.get("HX-Request"):
        return render(request, "dashboard/_post-results.html", context)

    return render(request, "dashboard/index.html", context)


@staff_member_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)

        if form.is_valid():
            post = form.save()

            messages.success(
                request,
                f'Post "{post.title}" criado com sucesso.',
            )
            return redirect("dashboard:update_post", slug=post.slug)
    else:
        form = PostForm()

    return render(request, "dashboard/post_title.html", {"form": form})


@staff_member_required
@require_POST
def preview_post(request) -> JsonResponse:
    content = request.POST.get("content", "")
    rendered = render_markdown(content)
    return JsonResponse({"html": rendered})


@staff_member_required
def update_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)

        if form.is_valid():
            post = form.save()

            messages.success(
                request,
                f'Post "{post.title}" atualizado com sucesso.',
            )
            return redirect("dashboard:index")

    else:
        form = PostForm(instance=post)

    return render(
        request,
        "dashboard/update_post.html",
        {
            "form": form,
            "post": post,
            "post_count": Post.objects.count(),
        },
    )


@staff_member_required
@require_http_methods(["POST", "DELETE"])
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    post.delete()
    messages.success(request, f'Post "{post.title}" deletado com sucesso.')

    return redirect("dashboard:index")


@staff_member_required
@require_POST
def upload_cover(request, slug):
    post = get_object_or_404(Post, slug=slug)
    form = ImageForm(request.POST, request.FILES)

    if not form.is_valid():
        image_errors = form.errors.get("image")
        error = (
            str(image_errors[0])
            if image_errors
            else "Não foi possível enviar essa imagem."
        )
        return render(
            request,
            "dashboard/_upload-cover.html",
            {"post": post, "error": error},
        )

    cover = form.save(commit=False)
    cover.post = post
    cover.purpose = MyImage.Purpose.COVER
    cover.save()

    with cover.image.open("rb") as original:
        variants = process_cover_variants(original)

    storage = cover.image.storage
    directory = PurePosixPath(cover.image.name).parent / "variants"

    for width, variant in variants.items():
        name = directory / f"cover-{width}.webp"
        storage.save(str(name), variant)

    MyImage.objects.filter(pk=cover.pk).update(has_variants=True)

    post.cover = cover
    post.save(update_fields=["cover"])

    return render(request, "dashboard/_upload-cover.html", {"post": post})


@staff_member_required
@require_POST
def upload_content_image(request, post_id: int):
    post = get_object_or_404(Post, pk=post_id)
    uploaded_image = request.FILES.get("image")

    if not uploaded_image:
        return JsonResponse(
            {"error": "Nenhuma imagem foi enviada."},
            status=400,
        )

    try:
        with Image.open(uploaded_image) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                return JsonResponse(
                    {"error": "Formato de imagem não suportado."},
                    status=400,
                )

            image.verify()

        uploaded_image.seek(0)
        variants = process_content_variants(uploaded_image)
        uploaded_image.seek(0)

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
    ):
        return JsonResponse(
            {"error": "O arquivo enviado não é uma imagem válida."},
            status=400,
        )

    content_image = MyImage(
        image=uploaded_image,
        purpose=MyImage.Purpose.CONTENT,
        post=post,
    )
    content_image.save()

    storage = content_image.image.storage
    directory = PurePosixPath(content_image.image.name).parent / "variants"
    variant_urls = {}

    for name, variant in variants.items():
        saved_name = storage.save(
            str(directory / f"{name}.webp"),
            variant,
        )
        variant_urls[name] = storage.url(saved_name)

    MyImage.objects.filter(pk=content_image.pk).update(has_variants=True)

    return JsonResponse(
        {
            "uuid": str(content_image.uuid),
            "url": variant_urls["processed"],
        },
        status=201,
    )
