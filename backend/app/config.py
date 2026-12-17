from pathlib import Path
import os
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
UPLOAD_DIR = ROOT / "uploads"
REPORT_DIR = ROOT / "reports"
MAX_FILE_BYTES = 12 * 1024 * 1024
MAX_BATCH_COUNT = 12
ALLOWED_MIME = {"image/jpeg", "image/png"}
ALLOWED_SUFFIX = {".jpg", ".jpeg", ".png"}
_DEFAULT_FRONTEND_ORIGINS = (
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:5174,http://127.0.0.1:5174"
)
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", _DEFAULT_FRONTEND_ORIGINS).split(",")
    if origin.strip()
]

class Settings(BaseModel):
    model_name: str = "Faster R-CNN ResNet50 FPN V2 (COCO)"
    device: str = "cpu"

settings = Settings()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

