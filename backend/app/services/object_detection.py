from PIL import Image, ImageDraw, ImageFont
from app.models.detector import detector
from app.utils.image_utils import image_data_url

def detect(image: Image.Image, threshold: float):
    predictions = detector.predict(image, threshold)
    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)
    scale = max(1, round(min(image.size) / 420))
    for item in predictions:
        box = item["bbox"]
        draw.rectangle(box, outline="#24d5e8", width=3 * scale)
        label = f"{item['label']} · score {item['confidence']:.0%}"
        try:
            font = ImageFont.truetype("arial.ttf", 14 * scale)
        except OSError:
            font = ImageFont.load_default()
        left, top, right, bottom = draw.textbbox((box[0], box[1]), label, font=font)
        draw.rectangle((left, max(0, top - 2), right + 6, bottom + 3), fill="#102333")
        draw.text((left + 3, top), label, fill="white", font=font)
    return {"detected_objects": predictions, "annotated_image": image_data_url(annotated), "image_width": image.width, "image_height": image.height}

