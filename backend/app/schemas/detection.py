from pydantic import BaseModel, Field

class Detection(BaseModel):
    label: str
    confidence: float
    bbox: list[float] = Field(min_length=4, max_length=4)

