from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def process_cover_image(image_file):
    image = Image.open(image_file)

    image = ImageOps.exif_transpose(image)

    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "transparency" in image.info else "RGB")

    image = ImageOps.fit(
        image,
        (1200, 675),
        method=Image.Resampling.LANCZOS,
    )

    output = BytesIO()
    image.save(output, format="WEBP", quality=85)
    output.seek(0)

    return ContentFile(output.getvalue())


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
