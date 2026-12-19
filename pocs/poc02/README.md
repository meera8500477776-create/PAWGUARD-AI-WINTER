# POC-02: cat/dog classification
Real Oxford-IIIT Pet dataset: https://www.robots.ox.ac.uk/~vgg/data/pets/
Torchvision downloads the full image and annotation archives (roughly 800 MB); the default training subset is 800 images from trainval, split stratified 80/20, and 800 from the official independent test split. Species labels come from official annotations. Review original dataset terms before redistribution; no dataset is committed.
Run from repository root after setup.bat:
```cmd
.venv\Scripts\python -m pip install -r pocs\poc02\requirements.txt
.venv\Scripts\python -m pocs.poc02.train --epochs 3 --limit 800
.venv\Scripts\python -m pocs.poc02.predict "C:\path\pet.jpg"
```
Outputs: model.pt and metrics.json with held-out precision, recall, F1, accuracy, confusion matrix and training history. Frozen ImageNet-pretrained MobileNetV3 backbone; only final linear head is trained. CPU supported. No measured accuracy yet; training and live inference pending. Closed-set cat/dog classification is not a stray-animal health assessment.
