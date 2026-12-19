"""CPU ONNX AP-10K animal pose inference using RTMPose and YOLO."""
import argparse
import json
import contextlib
import sys
from pathlib import Path

MODEL = "https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-ap10k_pt-aic-coco_210e-256x256-7a041aa1_20230206.zip"
LINKS = [(0,1),(0,2),(1,2),(2,3),(3,4),(3,5),(5,6),(6,7),(3,8),(8,9),(9,10),(4,11),(11,12),(12,13),(4,14),(14,15),(15,16)]

def visible_points(points, scores, threshold):
    return [{"index": i, "x": float(p[0]), "y": float(p[1]), "confidence": float(s)}
            for i, (p, s) in enumerate(zip(points, scores)) if s >= threshold]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image")
    p.add_argument("--checkpoint", default=MODEL)
    p.add_argument("--threshold", type=float, default=.4)
    p.add_argument("--output", default="outputs/poc03")
    a = p.parse_args()
    if not 0 <= a.threshold <= 1:
        p.error("threshold must be between 0 and 1")
    with contextlib.redirect_stdout(sys.stderr):
        import cv2
        from rtmlib import RTMPose
        from ultralytics import YOLO
        image = cv2.imread(a.image)
        if image is None:
            p.error("Cannot read image")
        detector = YOLO("yolo11n.pt")
        classes = [i for i,n in detector.names.items() if n in {"dog","cat","horse","sheep","cow","elephant","bear","zebra","giraffe"}]
        result = detector.predict(image, classes=classes, conf=.35, device="cpu", verbose=False)[0]
        boxes = result.boxes.xyxy.cpu().numpy()
        records = []
        if len(boxes):
            model = RTMPose(onnx_model=a.checkpoint, model_input_size=(256,256), backend="onnxruntime", device="cpu")
            points, scores = model(image, boxes)
            if len(points) != len(boxes) or len(scores) != len(boxes):
                raise RuntimeError("Pose and detection count mismatch")
            for i,(pts,sc) in enumerate(zip(points,scores)):
                if len(pts)!=17 or len(sc)!=17:
                    raise RuntimeError("Expected 17 AP-10K landmarks")
                visible = visible_points(pts,sc,a.threshold)
                records.append({"animal":result.names[int(result.boxes.cls[i].item())],"bbox":boxes[i].tolist(),"landmarks":visible,"posture":"unknown","posture_reason":"No validated posture classifier implemented"})
        for record in records:
            lookup = {v["index"]:(int(v["x"]),int(v["y"])) for v in record["landmarks"]}
            for left,right in LINKS:
                if left in lookup and right in lookup:
                    cv2.line(image,lookup[left],lookup[right],(40,190,240),2)
            for point in lookup.values():
                cv2.circle(image,point,4,(50,220,90),-1)
        out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
        if not cv2.imwrite(str(out/"skeleton.jpg"),image):
            raise RuntimeError("Could not save image")
        (out/"pose.json").write_text(json.dumps({"model":"RTMPose-m AP-10K ONNX","animals":records},indent=2))
    print(json.dumps(records,indent=2))

if __name__ == "__main__":
    main()
