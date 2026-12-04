from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

COVER_SIZES = (
    (480, 270),
    (800, 450),
    (1200, 675),
)

CONTENT_VARIANTS = (
    ("processed", 1600, 75),
    ("zoom", 2400, 95),
)


def process_cover_variants(image_file) -> dict[int, ContentFile]:
    variants = {}

    with Image.open(image_file) as source:
        image = ImageOps.exif_transpose(source)

        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if "transparency" in image.info else "RGB")

        for width, height in COVER_SIZES:
            resized = ImageOps.fit(
                image,
                (width, height),
                method=Image.Resampling.LANCZOS,
            )

            output = BytesIO()
            resized.save(output, format="WEBP", quality=85)
            variants[width] = ContentFile(
                output.getvalue(),
                name=f"cover-{width}.webp",
            )

    return variants


def process_content_variants(image_file) -> dict[str, ContentFile]:
    variants = {}

    with Image.open(image_file) as source:
        image = ImageOps.exif_transpose(source)

        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if "transparency" in image.info else "RGB")

        for name, max_width, quality in CONTENT_VARIANTS:
            if image.width > max_width:
                height = round(image.height * max_width / image.width)
                resized = image.resize(
                    (max_width, height),
                    Image.Resampling.LANCZOS,
                )
            else:
                resized = image.copy()

            output = BytesIO()
            resized.save(output, format="WEBP", quality=quality)
            variants[name] = ContentFile(
                output.getvalue(),
                name=f"{name}.webp",
            )

    return variants
