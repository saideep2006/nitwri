from io import BytesIO
from PIL import Image
import pytest
from app.services.image_processing import transform
from app.services.robustness_engine import iou, compare
from app.services.report_generator import generate_report

def image(): return Image.new("RGB", (100, 80), "white")

@pytest.mark.parametrize("kind", ["brightness", "contrast", "blur", "rotation", "noise", "resize"])
def test_transformations(kind):
    result = transform(image(), kind)
    assert result.width > 0 and result.height > 0

def test_invalid_transform_parameter():
    with pytest.raises(ValueError): transform(image(), "brightness", {"brightness": 300})

def test_iou():
    assert iou([0,0,10,10],[5,5,15,15]) == pytest.approx(1/7)

def test_match_and_zero_detection_metrics():
    item = {"label":"cat", "confidence":.9, "bbox":[0,0,10,10]}
    metrics = compare([item], [dict(item, confidence=.8)])
    assert metrics["matched_count"] == 1 and metrics["detection_consistency"] == 100
    assert compare([],[])["detection_consistency"] == 100
    assert compare([], [item])["detection_consistency"] == 0

def test_report_pdf():
    data = {"analysis_id":"id", "created_at":"2026-12-11", "model":"model", "confidence_threshold":.5, "analysis_mode":"basic", "results":[{"image_name":"a.png", "detected_objects":[], "robustness":[]}]}
    assert generate_report(data).startswith(b"%PDF")

