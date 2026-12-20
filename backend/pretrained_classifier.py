"""General image classifier fallback; not a custom pet classifier."""
import threading
_lock = threading.Lock()
_model = None

def classify_image(path):
    import torch
    from PIL import Image, ImageOps
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    global _model
    weights = MobileNet_V3_Small_Weights.DEFAULT
    with _lock:
        if _model is None:
            _model = mobilenet_v3_small(weights=weights).eval()
        with Image.open(path) as image:
            tensor = weights.transforms()(ImageOps.exif_transpose(image).convert("RGB")).unsqueeze(0)
        with torch.inference_mode():
            scores, indices = _model(tensor).softmax(1)[0].topk(5)
    predictions = [{"label": weights.meta["categories"][int(i)], "confidence": float(s)} for s,i in zip(scores,indices)]
    return {"model":"MobileNet V3 Small / ImageNet", "prediction":predictions[0]["label"], "predictions":predictions, "custom_checkpoint":False, "limitation":"General ImageNet labels, not a validated pet species or veterinary classifier."}
