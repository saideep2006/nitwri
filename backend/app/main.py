from contextlib import asynccontextmanager
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import FRONTEND_ORIGINS
from app.models.detector import detector
from app.routes.detection import router as detection_router
from app.routes.transformation import router as transformation_router
from app.routes.analysis import router as analysis_router
from app.routes.reports import router as reports_router
from app.services.shapeshifter_adapter import status as shapeshifter_status

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="AI VisionGuard API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=FRONTEND_ORIGINS, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(detection_router, prefix="/api")
app.include_router(transformation_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")
app.include_router(reports_router, prefix="/api")

@app.exception_handler(RuntimeError)
async def inference_error(request: Request, exc: RuntimeError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AI VisionGuard API", "detector_loaded": detector._model is not None,
            "model": "Faster R-CNN ResNet50 FPN V2 (COCO)", "device": detector._device if detector._model else "not_initialized", "shapeshifter": shapeshifter_status()}

FRONTEND_DIST = Path(os.getenv(
    "FRONTEND_DIST_DIR",
    str(Path(__file__).resolve().parents[2] / "frontend" / "dist"),
)).resolve()

def frontend_file(path: str = ""):
    index = FRONTEND_DIST / "index.html"
    if not index.is_file():
        raise HTTPException(status_code=404, detail="Frontend build is not installed")
    if path:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        candidate = (FRONTEND_DIST / path).resolve()
        if candidate.is_relative_to(FRONTEND_DIST) and candidate.is_file():
            return FileResponse(candidate)
        if Path(path).suffix:
            raise HTTPException(status_code=404, detail="Not Found")
    return FileResponse(index)

@app.get("/", include_in_schema=False)
def frontend_home():
    return frontend_file()

@app.get("/{path:path}", include_in_schema=False)
def frontend_routes(path: str):
    return frontend_file(path)

