from fastapi.testclient import TestClient
from app.main import app
from io import BytesIO
from PIL import Image

def test_health():
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200 and response.json()["status"] == "ok"
    assert response.json()["detector_loaded"] is False

def test_upload_type_validation():
    response = TestClient(app).post("/api/detect", files={"images": ("bad.gif", b"bad", "image/gif")}, data={"confidence_threshold": "0.5"})
    assert response.status_code == 415

def test_transform_endpoint_returns_image():
    image = BytesIO()
    Image.new("RGB", (24, 20), "white").save(image, format="PNG")
    response = TestClient(app).post("/api/transform", files={"images": ("sample.png", image.getvalue(), "image/png")}, data={"transformations": '[{"type":"brightness","parameters":{"brightness":-20}}]'})
    assert response.status_code == 200
    assert response.json()["results"][0]["transformations"][0]["transformation"] == "brightness"

