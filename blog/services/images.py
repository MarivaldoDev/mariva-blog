from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

COVER_SIZES = (
    (480, 270),
    (800, 450),
    (1200, 675),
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


def process_cover_image(image_file) -> ContentFile:
    return process_cover_variants(image_file)[1200]


def process_content_image(image_file):
    image = Image.open(image_file)

    image = ImageOps.exif_transpose(image)

    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "transparency" in image.info else "RGB")

    if image.width > 1200:
        new_height = round(image.height * 1200 / image.width)
        image = image.resize(
            (1200, new_height),
            Image.Resampling.LANCZOS,
        )

    output = BytesIO()
    image.save(output, format="WEBP", quality=85)
    output.seek(0)

    return ContentFile(output.getvalue())
