# POC-03 Animal pose
Pretrained AP-10K pose inference, using MMPose and YOLO animal bounding boxes. No pose training or validated posture classification has been performed. All posture results are unknown until a separately evaluated posture method exists.
Official dataset: https://github.com/AlexTheBad/AP-10K
Model configs and checkpoints: https://github.com/open-mmlab/mmpose/tree/main/configs/animal_2d_keypoint
Follow the official MMPose installation instructions in a separate Python environment: https://mmpose.readthedocs.io/en/latest/installation.html
Install compatible CPU PyTorch, MMCV, MMEngine, MMPose, Ultralytics and OpenCV. Windows MMCV wheel compatibility is not yet verified; do not assume installation succeeds.
Download an AP-10K top-down model config (including inherited configs) and its corresponding checkpoint from the official model zoo. Review dataset and checkpoint terms before redistribution.
From the repository root:
```cmd
python -m pocs.poc03.pose "C:\path\animal.jpg" --config "C:\mmpose\configs\path\model.py" --checkpoint "C:\models\model.pth"
```
Outputs: outputs/poc03/skeleton.jpg and pose.json. The model has 17 AP-10K landmarks; visibility depends on confidence and occlusion. YOLO and pose inference are not yet tested here. Unit tests exercise confidence filtering only. No medical or injury conclusions.
