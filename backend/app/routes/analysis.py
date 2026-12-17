import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from app.config import MAX_BATCH_COUNT, settings
from app.utils.image_utils import read_image, image_data_url
from app.services.object_detection import detect
from app.services.robustness_engine import evaluate, SUPPORTED
from app.services.shapeshifter_adapter import status as shapeshifter_status

router = APIRouter()
ANALYSES: dict[str, dict] = {}

@router.post("/analyze")
async def analyze(images: list[UploadFile] = File(...), analysis_mode: str = Form("basic"), confidence_threshold: float = Form(0.75), transformations: str = Form("[]")):
    if analysis_mode not in {"basic", "robustness"}: raise HTTPException(422, "analysis_mode must be basic or robustness")
    if not 0.01 <= confidence_threshold <= 0.99: raise HTTPException(422, "confidence_threshold must be between 0.01 and 0.99")
    if not images or len(images) > MAX_BATCH_COUNT: raise HTTPException(413, f"Upload between 1 and {MAX_BATCH_COUNT} images.")
    try: specs = json.loads(transformations)
    except ValueError as exc: raise HTTPException(422, "transformations must be a JSON array") from exc
    if not isinstance(specs, list): raise HTTPException(422, "transformations must be a JSON array")
    if analysis_mode == "robustness" and not specs: raise HTTPException(422, "Select at least one transformation for robustness evaluation")
    if any(not isinstance(s, dict) or s.get("type") not in SUPPORTED for s in specs): raise HTTPException(422, "Unsupported transformation selected")
    analysis_id = str(uuid.uuid4())
    results = []
    for upload in images:
        image, name = await read_image(upload)
        original = detect(image, confidence_threshold)
        try:
            comparisons = evaluate(image, original["detected_objects"], specs, confidence_threshold) if analysis_mode == "robustness" else []
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(422, f"Invalid transformation settings: {exc}") from exc
        results.append({"image_name": name, "original_image": image_data_url(image), **original, "robustness": comparisons})
    payload = {"analysis_id": analysis_id, "created_at": datetime.now(timezone.utc).isoformat(), "total_images": len(results), "analysis_mode": analysis_mode,
               "model": settings.model_name, "confidence_threshold": confidence_threshold, "device": "CUDA" if __import__("torch").cuda.is_available() else "CPU", "results": results,
               "shapeshifter": shapeshifter_status()}
    ANALYSES[analysis_id] = payload
    if len(ANALYSES) > 30:
        ANALYSES.pop(next(iter(ANALYSES)))
    return payload

