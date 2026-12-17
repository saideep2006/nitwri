from threading import Lock
from app.config import settings

class Detector:
    def __init__(self):
        self._model = None
        self._lock = Lock()
        self._device = "cpu"
        self._error = None

    def load(self):
        with self._lock:
            if self._model is not None:
                return
            if self._error:
                raise RuntimeError(self._error)
            try:
                import torch
                from torchvision.models.detection import fasterrcnn_resnet50_fpn_v2, FasterRCNN_ResNet50_FPN_V2_Weights
                weights = FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT
                self._device = "cuda" if torch.cuda.is_available() else "cpu"
                self._model = fasterrcnn_resnet50_fpn_v2(weights=weights).to(self._device).eval()
                self._labels = weights.meta["categories"]
            except Exception as exc:
                self._error = f"Could not load pretrained Faster R-CNN weights. Check PyTorch/Torchvision compatibility and network access for the first model download. Details: {exc}"
                raise RuntimeError(self._error) from exc

    def predict(self, image, threshold: float):
        self.load()
        import torch
        from torchvision.transforms.functional import to_tensor
        tensor = to_tensor(image).to(self._device)
        with torch.inference_mode():
            output = self._model([tensor])[0]
        results = []
        for box, label, score in zip(output["boxes"].cpu(), output["labels"].cpu(), output["scores"].cpu()):
            confidence = float(score)
            if confidence < threshold:
                continue
            idx = int(label)
            results.append({"label": self._labels[idx] if idx < len(self._labels) else str(idx),
                            "confidence": round(confidence, 6),
                            "bbox": [round(float(x), 2) for x in box.tolist()]})
        return results

detector = Detector()

