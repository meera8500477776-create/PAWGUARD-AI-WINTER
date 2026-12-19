# POC-05 Missing animal matching
Local pretrained MobileNetV3 embeddings, 576-dimensional pooled features, cosine ranking. This is generic visual similarity, not validated individual pet re-identification. No identity probabilities or automatic owner notifications.
Use consented photographs in a local gallery folder; do not commit images, private locations or indexes. Image paths are stored locally in the index. Same file path is excluded from results, but duplicate copies may still appear.
From the repository root after installing compatible torch/torchvision and Pillow:
```cmd
.venv\Scripts\python -m pocs.poc05.match index data\sightings
.venv\Scripts\python -m pocs.poc05.match search dog.jpg --top 5
.venv\Scripts\python -m pytest tests/test_matching.py -q
```
First run downloads pretrained weights. No measured retrieval accuracy or live inference yet. Future evaluation requires identity-labelled distinct photos per pet, reporting recall@K and false matches. Windows PyTorch Application Control blocker remains unresolved.
