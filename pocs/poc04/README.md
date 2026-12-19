# POC-04: Animal instance segmentation
Uses genuine pretrained YOLO11n-seg inference, not a trained custom segmentation model.
From the repository root after setup.bat:
```cmd
.venv\Scripts\python -m pocs.poc04.segment "C:\path\animal.jpg"
.venv\Scripts\python -m pytest tests/test_segmentation.py -q
```
First inference downloads the model weights. Outputs: overlay.jpg, segmentation.json, per-instance binary masks and transparent PNG cutouts in outputs/poc04. Use a fresh output directory for each image to avoid stale files.
COCO-pretrained weights: https://docs.ultralytics.com/tasks/segment/
Dataset: https://cocodataset.org/
Ultralytics AGPL-3.0 obligations apply; verify model and image licences before deployment.
Masks can miss occluded animals or include background. Coverage is image pixel coverage, not body condition or injury severity. No segmentation accuracy or live inference has been measured yet.
