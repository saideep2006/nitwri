from io import BytesIO
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from fastapi import HTTPException, UploadFile
from app.config import MAX_FILE_BYTES, ALLOWED_MIME, ALLOWED_SUFFIX

async def read_image(upload: UploadFile) -> tuple[Image.Image, str]:
    name = Path(upload.filename or "image").name
    if Path(name).suffix.lower() not in ALLOWED_SUFFIX or upload.content_type not in ALLOWED_MIME:
        raise HTTPException(415, f"{name}: upload a JPG or PNG image.")
    data = await upload.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(413, f"{name}: image exceeds the 12 MB limit.")
    try:
        image = Image.open(BytesIO(data))
        image.verify()
        image = Image.open(BytesIO(data)).convert("RGB")
        if image.width * image.height > 30_000_000:
            raise HTTPException(413, f"{name}: image dimensions exceed 30 megapixels.")
        return image, name
    except Image.DecompressionBombError as exc:
        raise HTTPException(413, f"{name}: image dimensions exceed the safe decode limit.") from exc
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(400, f"{name}: file is not a valid image.") from exc

def image_data_url(image: Image.Image) -> str:
    from base64 import b64encode
    output = BytesIO()
    image.save(output, format="JPEG", quality=88)
    return "data:image/jpeg;base64," + b64encode(output.getvalue()).decode("ascii")

