"""Pretrained YOLO instance segmentation for real animal images."""
import argparse
import json
from pathlib import Path
from pocs.poc01.detect import ANIMALS

def foreground_mask(mask, width, height):
    import cv2
    import numpy as np
    binary = (np.asarray(mask) > .5).astype(np.uint8) * 255
    return cv2.resize(binary, (width, height), interpolation=cv2.INTER_NEAREST)

def extract_rgba(image, mask):
    import cv2
    rgba = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)
    rgba[:,:,3] = mask
    rgba[mask == 0,:3] = 0
    return rgba

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image")
    p.add_argument("--output", default="outputs/poc04")
    p.add_argument("--confidence", type=float, default=.35)
    a = p.parse_args()
    if not 0 < a.confidence <= 1:
        p.error("confidence must be in (0, 1]")
    import cv2
    import numpy as np
    from ultralytics import YOLO
    image = cv2.imread(a.image)
    if image is None:
        p.error("Cannot read image")
    h,w = image.shape[:2]
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    model = YOLO("yolo11n-seg.pt")
    classes = [i for i,n in model.names.items() if n in ANIMALS]
    result = model.predict(image, classes=classes, conf=a.confidence,
                           retina_masks=True, device="cpu", verbose=False, agnostic_nms=True, iou=.7)[0]
    records = []
    def save(name, array):
        if not cv2.imwrite(str(out/name), array):
            raise RuntimeError("Failed to save "+name)
    if result.masks is not None:
        masks = result.masks.data.cpu().numpy()
        if len(masks) != len(result.boxes):
            raise RuntimeError("Mask and box count mismatch")
        for i,(mask,box) in enumerate(zip(masks,result.boxes)):
            binary = foreground_mask(mask,w,h)
            name = result.names[int(box.cls.item())]
            mask_name = f"mask_{i}.png"
            cutout_name = f"animal_{i}.png"
            save(mask_name,binary)
            save(cutout_name,extract_rgba(image,binary))
            records.append({"animal":name,"confidence":float(box.conf.item()),
                            "bbox":box.xyxy[0].tolist(),"mask":mask_name,
                            "cutout":cutout_name,"foreground_pixels":int(np.count_nonzero(binary)),
                            "image_coverage":float(np.count_nonzero(binary)/(w*h))})
    save("overlay.jpg",result.plot())
    report = {"model":"yolo11n-seg.pt","pretrained":True,"class_agnostic_nms":True,"nms_iou":.7,"count":len(records),
              "animals":records,"inference_ms":result.speed.get("inference")}
    (out/"segmentation.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
