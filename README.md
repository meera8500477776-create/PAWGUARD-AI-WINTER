# PAWGUARD AI — Every Paw Deserves Warmth

An animal welfare prototype for AWS Winter Hacks 2026. PAWGUARD connects animal sightings, local computer vision, winter exposure screening and human-reviewed rescue coordination. It is not a veterinary or emergency dispatch service.

## Features
- YOLO11n animal detection and segmentation; custom MobileNetV3 cat/dog classifier; AP-10K ONNX pose adapter; short-video centroid movement analysis.
- Visual similarity search for missing animals (not identity verification).
- Open-Meteo live weather, transparent exposure rules and DBSCAN geographic hotspots.
- AWS Strands Agents with local Ollama, weather/shelter/proposal tools and mandatory human approval.
- Simulated rescue tracking over WebSockets, shelter capacity, adoption, demo donations and ML evaluation dashboard.

## Architecture
React / TypeScript / Vite → FastAPI → SQLite and private image storage. Local PyTorch, OpenCV, ONNX Runtime and Ollama provide inference; Open-Meteo provides weather and Leaflet/OpenStreetMap provides maps. Strands orchestrates tools; the server validates proposals and role permissions. No paid AWS API or cloud billing is required by the local implementation.

## Windows setup
Install Git, Python 3.11, Node.js 22 and Ollama. Clone this repository and select the integration branch until merged.
```cmd
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\realtime-requirements.txt
.venv\Scripts\python -m backend.create_admin
start_backend.bat
```
If Windows blocks PyTorch DLLs, use the official CPU wheels from https://download.pytorch.org/whl/cpu.
In a second terminal:
```cmd
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. For agent tools, run `ollama pull qwen2.5:3b` and ensure Ollama is running. Model downloads and classifier training require disk space and internet access.

## Reproduce the ML work
```cmd
.venv\Scripts\python -m pocs.poc01.detect --source dog.jpg
.venv\Scripts\python -m pocs.poc02.train
.venv\Scripts\python -m pocs.poc02.predict dog.jpg
.venv\Scripts\python -m pocs.poc03.pose dog.jpg
.venv\Scripts\python -m pocs.poc04.segment dog.jpg
.venv\Scripts\python -m pytest -q
```
Use a permitted local image in place of dog.jpg. See individual POC directories for matching, weather, clustering and agent commands.

## Evidence and limitations
A reported local Oxford-IIIT Pet experiment trained a binary classifier on 640 images, validated on 160 and evaluated on 800 official test images: 785 correct (98.125%), confusion matrix [[245,13],[2,540]] (cat,dog). This is a limited closed-set experiment, not a clinical or field benchmark. Reproduce locally to generate the metrics artifact; weights and datasets are not bundled.
Local smoke tests reported actual detection, segmentation, similarity, weather, clustering and Strands tool calls. ONNX pose inference, movement video inference and complete public browser workflows still require runtime verification.
[System integration CI](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50509620084) and [POC CI](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50509620028) passed on the administrator restart fix. CI does not prove live model inference.

## Reviewer demo
See [architecture and demo guide](docs/DEMO.md). Use fictional data only. The optional Cloudflare quick tunnel is temporary, invitation-gated and not production-hardened. Never publish invitation secrets, passwords or personal animal sighting data.

## Attribution and safety
Ultralytics YOLO (https://github.com/ultralytics/ultralytics) is AGPL-3.0 or commercially licensed; review and comply with applicable obligations before distribution or network deployment. Dataset sources: COCO (https://cocodataset.org/), Oxford-IIIT Pet (https://www.robots.ox.ac.uk/~vgg/data/pets/), AP-10K. Review model and dataset terms separately. Map attribution must remain visible.
AWS Strands: https://strandsagents.com/ ; weather: https://open-meteo.com/ .
AI assistance: OpenAI ChatGPT assisted architecture, code, tests, troubleshooting and documentation. Local execution and evidence were supplied by the project developer. No real dispatch, payment, adoption transfer or medical diagnosis is performed. Event rules and eligibility must be checked against the official event site.
