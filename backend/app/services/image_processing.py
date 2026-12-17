import cv2
import numpy as np
from PIL import Image

DEFAULTS = {"brightness": 0, "contrast": 1.25, "blur": 2, "rotation": 10, "noise": 12, "resize": 0.75}
def transform(image: Image.Image, kind: str, params: dict | None = None) -> Image.Image:
    p = {**DEFAULTS, **(params or {})}
    arr = np.asarray(image.convert("RGB"))
    if kind == "brightness":
        value = float(p["brightness"])
        if not -100 <= value <= 100: raise ValueError("brightness must be between -100 and 100")
        result = np.clip(arr.astype(np.float32) + value, 0, 255).astype(np.uint8)
    elif kind == "contrast":
        value = float(p["contrast"])
        if not 0.4 <= value <= 2.5: raise ValueError("contrast must be between 0.4 and 2.5")
        result = cv2.convertScaleAbs(arr, alpha=value, beta=0)
    elif kind == "blur":
        value = int(p["blur"])
        if not 1 <= value <= 15: raise ValueError("blur kernel must be between 1 and 15")
        kernel = value if value % 2 else value + 1
        result = cv2.GaussianBlur(arr, (kernel, kernel), 0)
    elif kind == "rotation":
        value = float(p["rotation"])
        if not -45 <= value <= 45: raise ValueError("rotation must be between -45 and 45 degrees")
        h, w = arr.shape[:2]
        matrix = cv2.getRotationMatrix2D((w / 2, h / 2), value, 1)
        result = cv2.warpAffine(arr, matrix, (w, h), borderMode=cv2.BORDER_REFLECT)
    elif kind == "noise":
        value = float(p["noise"])
        if not 0 <= value <= 40: raise ValueError("noise sigma must be between 0 and 40")
        rng = np.random.default_rng(42)
        result = np.clip(arr.astype(np.float32) + rng.normal(0, value, arr.shape), 0, 255).astype(np.uint8)
    elif kind == "resize":
        value = float(p["resize"])
        if not 0.5 <= value <= 1.5: raise ValueError("resize scale must be between 0.5 and 1.5")
        h, w = arr.shape[:2]
        result = cv2.resize(arr, (max(1, round(w * value)), max(1, round(h * value))), interpolation=cv2.INTER_AREA if value < 1 else cv2.INTER_CUBIC)
    else:
        raise ValueError(f"Unsupported transformation: {kind}")
    return Image.fromarray(result)

