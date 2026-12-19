# PAWGUARD AI — Every Paw Deserves Warmth

> They cannot ask for help. But AI can help us notice them.

A **new, open-source AWS Winter Hacks 2026** animal welfare prototype. This is **not** an emergency rescue dispatch system or a veterinary diagnostic tool.

## POC-01 — Real animal detection (pretrained model)

- YOLO11n (COCO-pretrained), OpenCV, Python 3.11.
- Input: real image, recorded video, or webcam.
- Output: animal bounding boxes, class labels, per-frame counts, confidence scores, annotated previews and JSONL records.
- Animal classes supported by COCO: bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe.
- Counts are **per frame**, not unique tracked animals.
- Training status: **pretrained model only**; no model has yet been trained by this team.

### Windows CMD quickstart

Install Python 3.11 and Git first.

```cmd
git clone https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER.git
cd PAWGUARD-AI-WINTER
setup.bat
start.bat --source "C:\path\to\animal.jpg"
start.bat --source "C:\path\to\animals.mp4"
start.bat --source 0 --show
```

The initial execution downloads model weights. All inference in this POC runs locally on CPU. Press **q** to quit the webcam preview. The default limit is 300 frames; configure using `--max-frames`.

Results are saved in `outputs/poc01/`. `preview.jpg` and `detections.jsonl` are written for supported input; `annotated.mp4` is written for video/camera. Video output uses a fixed 15 FPS and is a preview, not an accurate timestamped export.

### Tests

```cmd
.venv\Scripts\python -m pytest -q
```

**Test disclosure:** Three synthetic-box unit tests passed in the development environment on December 19, 2026. Real YOLO inference, camera access, and GitHub Actions execution have **not yet been validated**. The model is downloaded separately; there is no animal dataset bundled in this repository.

### Licences and attribution

- Ultralytics YOLO11 model and framework: https://github.com/ultralytics/ultralytics — **AGPL-3.0** (or commercial licence); review its source-disclosure obligations before deploying. This project aims to remain open-source.
- Model was pretrained on COCO: https://cocodataset.org/
- Use animal images/videos only with appropriate permissions. No sample animals, model weights, or private location information are committed.

## Planned POCs

1. Animal detection — initial implementation and unit tests.
2. Custom Oxford-IIIT Pet classification — pending real-data training and evaluation.
3. Animal pose estimation — pending.
4. Animal segmentation — pending.
5. Missing animal image similarity — pending.
6. Live weather (Open-Meteo) — pending.
7. Rescue hotspot DBSCAN — pending (demo data labelled).
8. AWS Strands Agents + local Ollama — pending actual tool-calling test.

Planned platform: FastAPI, SQLite, React/TypeScript, human-approved rescue workflow, AWS Strands Agents, and optional AWS Amplify public hosting if a **strict ₹0/no-billing** path is available. No paid AWS services are required for the local POCs.

## Safety

Never approach distressed or dangerous animals; seek qualified rescue services. Do not rely on classification confidence to infer animal health. Rescue missions, shelter capacity, volunteers and Snowy are fictional demonstrations until verified otherwise. Approval is mandatory before real-world rescue coordination.

## Hackathon

Official event: https://www.wemakedevs.org/aws/winter ; rules: https://www.wemakedevs.org/aws/winter/rules . Deadline: **December 20, 2026, midnight IST**. AI coding assistance used: OpenAI ChatGPT GPT-6.
