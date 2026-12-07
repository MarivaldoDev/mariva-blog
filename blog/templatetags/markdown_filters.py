from uuid import UUID
from xml.etree import ElementTree

import markdown
import nh3
from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe
from django.utils.text import Truncator
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

from media.models import Image as MediaImage

register = template.Library()

ALLOWED_TAGS = {
    "a",
    "blockquote",
    "br",
    "code",
    "del",
    "em",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "hr",
    "li",
    "ol",
    "p",
    "pre",
    "strong",
    "table",
    "tbody",
    "td",
    "tfoot",
    "th",
    "thead",
    "tr",
    "ul",
    "img",
    "span",
}

ALLOWED_ATTRIBUTES = {
    "a": {"href", "title"},
    "code": {"class"},
    "img": {
        "src",
        "alt",
        "title",
        "data-zoom",
        "loading",
        "decoding",
        "role",
        "tabindex",
        "aria-label",
    },
}

ALLOWED_URL_SCHEMES = {"http", "https", "mailto"}

IMAGE_SCHEME = "image:"


def resolve_content_image(value: str) -> MediaImage | None:
    try:
        image_uuid = UUID(value)
    except ValueError, TypeError:
        return None

    return (
        MediaImage.objects.filter(
            uuid=image_uuid,
            purpose=MediaImage.Purpose.CONTENT,
        )
        .only("image", "purpose")
        .first()
    )


class ImageShortcodeTreeprocessor(Treeprocessor):
    def run(self, root):
        parents = {child: parent for parent in root.iter() for child in parent}

        for element in list(root.iter("img")):
            src = element.get("src", "")
            if not src.startswith(IMAGE_SCHEME):
                continue

            image = resolve_content_image(src[len(IMAGE_SCHEME) :].strip())
            if image is None or not image.image:
                self._replace_with_placeholder(element, parents.get(element))
                continue

            element.set(
                "src",
                image.content_variant_url("processed") or image.image.url,
            )
            element.set("loading", "lazy")
            element.set("decoding", "async")

            zoom_url = image.content_variant_url("zoom")
            if zoom_url:
                element.set("data-zoom", zoom_url)
                alt = element.get("alt", "").strip()
                element.set("role", "button")
                element.set("tabindex", "0")
                element.set(
                    "aria-label",
                    f"Ampliar imagem: {alt}" if alt else "Ampliar imagem",
                )

        return root

    @staticmethod
    def _replace_with_placeholder(element, parent):
        if parent is None:
            return

        placeholder = ElementTree.Element("span")
        placeholder.text = f"[imagem não encontrada: {element.get('alt') or 'Imagem'}]"
        placeholder.tail = element.tail
        parent.insert(list(parent).index(element), placeholder)
        parent.remove(element)


class ImageShortcodeExtension(Extension):
    def extendMarkdown(self, md):
        md.treeprocessors.register(
            ImageShortcodeTreeprocessor(md),
            "image_shortcode",
            5,
        )


@register.filter
def render_markdown(text: str) -> str:
    rendered = markdown.markdown(
        text,
        extensions=["fenced_code", "tables", "extra", ImageShortcodeExtension()],
    )

    sanitized = nh3.clean(
        rendered,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_URL_SCHEMES,
        strip_comments=True,
    )

    return mark_safe(sanitized)


@register.filter
def markdown_excerpt(text: str) -> str:
    plain_text = _markdown_plain_text(text)

    return Truncator(plain_text).words(32, truncate="…")


@register.filter
def reading_time(text: str) -> int:
    word_count = len(_markdown_plain_text(text).split())

    return max(1, (word_count + 199) // 200)


def _markdown_plain_text(text: str) -> str:
    rendered = markdown.markdown(
        text,
        extensions=["fenced_code", "tables", "extra"],
    )

    return " ".join(strip_tags(rendered).split())
