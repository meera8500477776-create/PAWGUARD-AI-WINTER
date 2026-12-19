"""AP-10K pose inference with explicit model configuration and checkpoint."""
import argparse
import json
from pathlib import Path

def visible_points(points, scores, threshold):
    return [{"index": i, "x": float(p[0]), "y": float(p[1]), "confidence": float(s)}
            for i, (p, s) in enumerate(zip(points, scores)) if s >= threshold]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image")
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--threshold", type=float, default=.4)
    p.add_argument("--output", default="outputs/poc03")
    a = p.parse_args()
    if not 0 <= a.threshold <= 1:
        p.error("threshold must be between 0 and 1")
    import cv2
    import numpy as np
    from mmpose.apis import init_model, inference_topdown
    from ultralytics import YOLO
    image = cv2.imread(a.image)
    if image is None:
        p.error("Cannot read image")
    model = init_model(a.config, a.checkpoint, device="cpu")
    meta = model.dataset_meta
    if meta.get("dataset_name") != "ap10k":
        raise ValueError("Use an AP-10K animal pose configuration")
    detector = YOLO("yolo11n.pt")
    classes = [i for i,n in detector.names.items() if n in {"dog","cat","horse","sheep","cow","elephant","bear","zebra","giraffe"}]
    detections = detector.predict(image, classes=classes, conf=.35, device="cpu", verbose=False)[0]
    boxes = detections.boxes.xyxy.cpu().numpy()
    results = inference_topdown(model, image, boxes) if len(boxes) else []
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    records = []
    for i, result in enumerate(results):
        pts = result.pred_instances.keypoints[0]
        scores = result.pred_instances.keypoint_scores[0]
        visible = visible_points(pts, scores, a.threshold)
        lookup = {v["index"]: (int(v["x"]), int(v["y"])) for v in visible}
        for left,right in meta["skeleton_links"]:
            if left in lookup and right in lookup:
                cv2.line(image, lookup[left], lookup[right], (40,190,240), 2)
        for point in lookup.values():
            cv2.circle(image, point, 4, (50,220,90), -1)
        records.append({"animal":detector.names[int(detections.boxes.cls[i].item())],
                        "bbox":boxes[i].tolist(),"landmarks":visible,
                        "posture":"unknown","posture_reason":"No validated posture classifier implemented"})
    if not cv2.imwrite(str(out/"skeleton.jpg"), image):
        raise RuntimeError("Could not save image")
    (out/"pose.json").write_text(json.dumps({"model":"AP-10K pretrained","animals":records},indent=2))
    print(json.dumps(records,indent=2))

if __name__ == "__main__":
    main()
