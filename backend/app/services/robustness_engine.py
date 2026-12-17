from app.services.image_processing import transform
from app.services.object_detection import detect

SUPPORTED = {"brightness", "contrast", "blur", "rotation", "noise", "resize"}
def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area_a = max(0, a[2]-a[0]) * max(0, a[3]-a[1])
    area_b = max(0, b[2]-b[0]) * max(0, b[3]-b[1])
    return intersection / (area_a + area_b - intersection) if area_a + area_b > intersection else 0.0

def compare(original, transformed, threshold=0.5):
    candidates = sorted(((iou(a["bbox"], b["bbox"]), ai, bi) for ai, a in enumerate(original) for bi, b in enumerate(transformed)
                        if a["label"] == b["label"] and iou(a["bbox"], b["bbox"]) >= threshold), reverse=True)
    used_a, used_b, matches = set(), set(), []
    for overlap, ai, bi in candidates:
        if ai not in used_a and bi not in used_b:
            used_a.add(ai); used_b.add(bi)
            matches.append({"label": original[ai]["label"], "iou": round(overlap, 4),
                            "original_confidence": original[ai]["confidence"],
                            "transformed_confidence": transformed[bi]["confidence"],
                            "confidence_change": round((transformed[bi]["confidence"] - original[ai]["confidence"]) * 100, 2)})
    n, m = len(original), len(transformed)
    consistency = (len(matches) / n * 100) if n else (100.0 if m == 0 else 0.0)
    confidence_change = (sum(x["confidence_change"] for x in matches) / len(matches)) if matches else 0.0
    return {"original_count": n, "transformed_count": m, "matched_count": len(matches),
            "lost_count": n-len(matches), "new_count": m-len(matches),
            "detection_consistency": round(consistency, 2), "average_original_confidence": round(sum(x["confidence"] for x in original)/n, 4) if n else 0,
            "average_transformed_confidence": round(sum(x["confidence"] for x in transformed)/m, 4) if m else 0,
            "confidence_change": round(confidence_change, 2), "robustness_score": round(consistency, 2), "matches": matches,
            "matching_policy": "Greedy highest-IoU one-to-one matching, same class, IoU >= 0.50"}

def evaluate(image, original_detections, transforms, threshold):
    comparisons = []
    for spec in transforms:
        kind = spec.get("type")
        altered = transform(image, kind, spec.get("parameters"))
        outcome = detect(altered, threshold)
        metrics = compare(original_detections, outcome["detected_objects"])
        comparisons.append({"transformation": kind, "parameters": spec.get("parameters", {}), "transformed_image": outcome["annotated_image"],
                            "transformed_detections": outcome["detected_objects"], "metrics": metrics})
    return comparisons

