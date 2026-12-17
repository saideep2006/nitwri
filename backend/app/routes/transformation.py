import json
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from app.config import MAX_BATCH_COUNT
from app.utils.image_utils import read_image, image_data_url
from app.services.image_processing import transform
from app.services.robustness_engine import SUPPORTED

router = APIRouter()

@router.post("/transform")
async def transform_images(images: list[UploadFile] = File(...), transformations: str = Form(...)):
    try: specs = json.loads(transformations)
    except ValueError as exc: raise HTTPException(422, "transformations must be a JSON array") from exc
    if not isinstance(specs, list) or not specs: raise HTTPException(422, "Select at least one transformation")
    if any(not isinstance(s, dict) or s.get("type") not in SUPPORTED for s in specs):
        raise HTTPException(422, "Unsupported transformation selected")
    if not images or len(images) > MAX_BATCH_COUNT: raise HTTPException(413, f"Upload between 1 and {MAX_BATCH_COUNT} images.")
    results = []
    for upload in images:
        image, name = await read_image(upload)
        items = []
        for spec in specs:
            try:
                output = transform(image, spec.get("type", ""), spec.get("parameters", {}))
                items.append({"transformation": spec["type"], "image": image_data_url(output)})
            except (ValueError, TypeError, KeyError) as exc: raise HTTPException(422, str(exc)) from exc
        results.append({"image_name": name, "transformations": items})
    return {"results": results}

