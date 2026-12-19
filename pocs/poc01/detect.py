"""Real, pretrained YOLO inference for animal images, videos and webcams."""
import argparse
import json
from collections import Counter
from pathlib import Path

ANIMALS = {"bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe"}


def animal_records(result, threshold):
    """Convert YOLO detections to serializable supported-animal records."""
    records = []
    for box in result.boxes:
        label = result.names[int(box.cls.item())]
        score = float(box.conf.item())
        if label in ANIMALS and score >= threshold:
            records.append({
                "animal": label,
                "confidence": round(score, 4),
                "xyxy": [round(float(x), 2) for x in box.xyxy[0].tolist()],
            })
    return records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, help="Image/video file, or webcam number 0")
    p.add_argument("--weights", default="yolo11n.pt", help="Pretrained YOLO weights")
    p.add_argument("--confidence", type=float, default=0.35)
    p.add_argument("--output", default="outputs/poc01")
    p.add_argument("--show", action="store_true")
    p.add_argument("--max-frames", type=int, default=300)
    a = p.parse_args()
    if not 0 < a.confidence <= 1 or a.max_frames < 1:
        p.error("Confidence must be in (0, 1], and max-frames >= 1")

    import cv2
    from ultralytics import YOLO

    source = int(a.source) if a.source.isdecimal() else a.source
    if isinstance(source, str) and not Path(source).is_file():
        p.error("Source file not found")
    out = Path(a.output)
    out.mkdir(parents=True, exist_ok=True)

    model = YOLO(a.weights)
    classes = [i for i, name in model.names.items() if name in ANIMALS]
    if not classes:
        raise RuntimeError("Weights contain no supported animal classes")
    stream = model.predict(
        source=source, stream=True, classes=classes, conf=a.confidence,
        device="cpu", verbose=False,
    )
    writer = None
    try:
        with (out / "detections.jsonl").open("w", encoding="utf-8") as log:
            for index, result in enumerate(stream):
                records = animal_records(result, a.confidence)
                row = {
                    "frame": index,
                    "counts": dict(Counter(r["animal"] for r in records)),
                    "detections": records,
                    "inference_ms": result.speed.get("inference"),
                }
                log.write(json.dumps(row) + "\n")
                print(json.dumps(row))
                frame = result.plot()
                if index == 0:
                    cv2.imwrite(str(out / "preview.jpg"), frame)
                is_video = isinstance(source, int) or Path(str(source)).suffix.lower() in {
                    ".mp4", ".avi", ".mov", ".mkv", ".webm",
                }
                if is_video:
                    if writer is None:
                        h, w = frame.shape[:2]
                        writer = cv2.VideoWriter(
                            str(out / "annotated.mp4"),
                            cv2.VideoWriter_fourcc(*"mp4v"), 15, (w, h),
                        )
                        if not writer.isOpened():
                            raise RuntimeError("Video writer failed")
                    writer.write(frame)
                if a.show:
                    cv2.imshow("PAWGUARD AI", frame)
                    if cv2.waitKey(1) & 255 == ord("q"):
                        break
                if index + 1 >= a.max_frames:
                    break
    finally:
        stream.close()
        if writer is not None:
            writer.release()
        if a.show:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
