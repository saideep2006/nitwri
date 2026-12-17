from pydantic import BaseModel
from typing import Any

class AnalysisResponse(BaseModel):
    analysis_id: str
    total_images: int
    analysis_mode: str
    model: str
    confidence_threshold: float
    results: list[dict[str, Any]]

