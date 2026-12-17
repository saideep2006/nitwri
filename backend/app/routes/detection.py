import uuid
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from app.config import MAX_BATCH_COUNT
from app.utils.image_utils import read_image, image_data_url
from app.services.object_detection import detect

router = APIRouter()

@router.post("/detect")
async def detect_images(images: list[UploadFile] = File(...), confidence_threshold: float = Form(0.75)):
    if not 0.01 <= confidence_threshold <= 0.99: raise HTTPException(422, "confidence_threshold must be between 0.01 and 0.99")
    if not images or len(images) > MAX_BATCH_COUNT: raise HTTPException(413, f"Upload between 1 and {MAX_BATCH_COUNT} images.")
    results = []
    for upload in images:
        image, name = await read_image(upload)
        results.append({"image_name": name, "original_image": image_data_url(image), **detect(image, confidence_threshold)})
    return {"analysis_id": str(uuid.uuid4()), "total_images": len(results), "analysis_mode": "basic", "results": results}

