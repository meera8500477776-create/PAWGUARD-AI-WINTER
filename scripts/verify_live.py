"""Run actual inference on a public upstream sample; no synthetic predictions."""
import json
import math
import hashlib
from pathlib import Path
from urllib.request import urlopen
from pocs.poc05.match import Embedder, rank
from pocs.poc06.weather import fetch

def main():
    out = Path("outputs/live-verification")
    out.mkdir(parents=True, exist_ok=True)
    evidence = {}
    def check(name, fn):
        try:
            evidence[name] = {"passed": True, "result": fn()}
        except Exception as exc:
            evidence[name] = {"passed": False, "error": str(exc)}
        finally:
            (out / "results.json").write_text(json.dumps(evidence, indent=2))
    def image_checks():
        from ultralytics import YOLO
        from PIL import Image
        url = "https://raw.githubusercontent.com/ultralytics/yolov5/master/data/images/zidane.jpg"
        # Upstream bus image contains people, not a reliable animal fixture.
        # Use the public PyTorch Hub dog sample instead.
        url = "https://raw.githubusercontent.com/pytorch/hub/master/images/dog.jpg"
        path = out / "dog.jpg"
        with urlopen(url, timeout=30) as response:
            path.write_bytes(response.read(10_000_000))
        with Image.open(path) as im:
            im.verify()
        result = YOLO("yolo11n.pt").predict(str(path), device="cpu", conf=.35, verbose=False)[0]
        dogs = [{"species": result.names[int(box.cls.item())], "confidence": float(box.conf.item()), "xyxy": box.xyxy[0].tolist()} for box in result.boxes if result.names[int(box.cls.item())] == "dog"]
        assert dogs, "No dog detected in upstream dog sample"
        return {"source": url, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "detections": dogs}
    def matching():
        from PIL import Image
        path = out / "dog.jpg"
        resized = out / "dog-resized.jpg"
        with Image.open(path) as im:
            im.resize((320, 320)).convert("RGB").save(resized)
        model = Embedder()
        matches = rank(model.encode(path), [{"image": "resized same photograph", "embedding": model.encode(resized)}])
        assert matches and math.isfinite(matches[0]["similarity"]) and matches[0]["similarity"] > .7
        return {"matches": matches, "limitation": "Same-photo robustness smoke test, not animal identity verification"}
    def weather():
        data = fetch(17.385, 78.4867)
        assert data["screening"]["level"] != "unknown"
        return {"source": data["source"], "retrieved_at": data["retrieved_at"], "current": data["weather"]["current"], "screening": data["screening"]}
    def route():
        url = "https://router.project-osrm.org/route/v1/driving/78.4867,17.385;78.4483,17.4326?overview=false"
        with urlopen(url, timeout=30) as response:
            data = json.load(response)
        assert data["code"] == "Ok" and data["routes"]
        item = data["routes"][0]
        assert item["distance"] > 0 and item["duration"] > 0
        return {"source": "OSRM public demo", "distance_m": item["distance"], "duration_s": item["duration"], "coordinates": "fixed public test coordinates"}
    check("detection", image_checks)
    def classification():
        from backend.pretrained_classifier import classify_image
        result = classify_image(out / "dog.jpg")
        assert len(result["predictions"]) == 5
        assert all(0 <= p["confidence"] <= 1 for p in result["predictions"])
        assert result["prediction"] == "Samoyed", result
        return result
    check("classification", classification)
    check("matching", matching)
    check("weather", weather)
    check("routing", route)
    print(json.dumps(evidence, indent=2))
    if not all(x["passed"] for x in evidence.values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
