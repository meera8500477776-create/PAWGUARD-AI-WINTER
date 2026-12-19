<p align="center"><img src="docs/assets/pawguard-banner.svg" alt="PAWGUARD AI — Every paw deserves warmth" width="100%"></p>

<p align="center">
  <img alt="AWS Winter Hacks 2026" src="https://img.shields.io/badge/AWS_Winter_Hacks-2026-D7B778?style=for-the-badge">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-173D4A?style=for-the-badge&logo=python&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-TypeScript-173D4A?style=for-the-badge&logo=react">
  <img alt="Strands" src="https://img.shields.io/badge/AWS-Strands_Agents-17463E?style=for-the-badge">
</p>
<p align="center"><a href="#the-mission">Mission</a> · <a href="#the-platform">Platform</a> · <a href="#system-architecture">Architecture</a> · <a href="#real-ml-evidence">ML evidence</a> · <a href="#run-locally">Quickstart</a> · <a href="docs/DEMO.md">Reviewer guide</a></p>

---

## The mission

**They cannot ask for help. Technology can help us notice them.**

Winter exposure, fragmented animal sightings and disconnected rescue resources can make it difficult for communities to coordinate animal welfare. PAWGUARD AI brings visual evidence, environmental context and human-reviewed rescue planning into one local-first prototype.

<table><tr><td align="center"><h2>15</h2>Feature areas</td><td align="center"><h2>12</h2>Website pages</td><td align="center"><h2>8</h2>AI proof-of-concepts</td><td align="center"><h2>98.125%</h2>Reported classifier test accuracy</td></tr></table>

> [!IMPORTANT]
> Research and hackathon prototype. Rescue operations, shelter examples, donations and adoption workflows are demonstrations, not real dispatch, payments or veterinary advice.

## Visual showcase

<p align="center"><img src="docs/assets/vision-gallery.svg" width="100%" alt="Illustrated detection, classification, pose and segmentation capabilities"></p>
<p align="center"><img src="docs/assets/rescue-gallery.svg" width="100%" alt="Illustrated reporting, weather, human review and shelter workflow"></p>

*Original conceptual illustrations, not screenshots or measured model outputs.*

## The platform

| Intelligence layer | Capability | Implementation |
|---|---|---|
| Vision | Animal detection | YOLO11n bounding boxes |
| Vision | Cat/dog classification | Custom-trained MobileNetV3 Small head |
| Vision | Animal pose | AP-10K RTMPose ONNX adapter |
| Vision | Movement | Short-video centroid displacement |
| Vision | Segmentation | YOLO11n-seg masks |
| Winter | Live weather | Open-Meteo |
| Winter | Exposure screening | Explainable temperature, rain and wind rules |
| Discovery | Missing animal matching | Embeddings and cosine similarity |
| Discovery | Geographic hotspots | Haversine DBSCAN |
| Rescue | Shelter matching | Distance and available capacity |
| Rescue | Agentic planning | AWS Strands + local Ollama |
| Rescue | Mission tracking | Human approval and WebSockets |
| Community | Donations | Simulated pledges |
| Community | Adoption | Demonstration listing and application workflow |
| Evaluation | ML Lab | Metrics, confusion matrix and readiness |

<details><summary><b>Explore all 12 website pages</b></summary>

| Page | Experience |
|---|---|
| Home | Mission and platform navigation |
| Account | Registration, login and profile |
| Report | Animal sighting and private image upload |
| Vision Studio | Detection, classification, pose, segmentation and movement |
| Winter Intelligence | Weather and exposure screening |
| Rescue Command | Hotspots, proposals and mission coordination |
| Volunteer | Assignments and simulated status updates |
| Shelters | Capacity and admissions |
| Missing Animals | Registry and visual matching |
| Adoption | Listings and applications |
| Donations | Demo campaigns and pledges |
| ML Lab | Evaluation and Strands assistant |

</details>

## System architecture

```mermaid
flowchart LR
    U["Citizen / coordinator / volunteer"] --> UI["React + TypeScript"]
    UI <-->|REST / WebSocket| API["FastAPI"]
    API --> AUTH["Role checks + sessions"]
    API --> DB[("SQLite + private uploads")]
    API --> CV["Local vision inference"]
    API --> GEO["Weather + DBSCAN"]
    API --> AG["AWS Strands Agents"]
    AG --> LLM["Ollama / Qwen"]
    AG --> TOOLS["Weather · shelters · proposal"]
    TOOLS --> GATE{"Human approval"}
    GATE -->|Approved| M["Simulated mission"]
    GATE -->|Rejected| STOP["No dispatch"]
    M --> API
    classDef core fill:#17463e,color:#fff,stroke:#d7b778
    class API,AG,GATE core
```

### Agentic intelligence with human control

Strands is the orchestration layer, not a decorative chatbot. Tools retrieve weather, discover shelter candidates and produce a constrained rescue proposal. The application validates the proposal and requires a human decision before a simulated mission can progress. The model cannot authorize dispatch.

```mermaid
sequenceDiagram
    actor C as Coordinator
    participant A as Strands agent
    participant T as Bound tools
    participant B as Backend
    C->>A: Analyze selected report
    A->>T: Weather and shelter lookup
    T-->>A: Tool results
    A->>T: Propose rescue
    T-->>C: Proposal and tool log
    C->>B: Explicit approval or rejection
    B-->>C: Validated simulated mission state
```

## Real ML evidence

### Custom classifier · Oxford-IIIT Pet

<table><tr><td align="center"><h2>98.125%</h2>Test accuracy</td><td align="center"><h2>785 / 800</h2>Correct predictions</td><td align="center"><h2>0.9783</h2>Macro F1</td></tr></table>

The reported local experiment used a frozen ImageNet-pretrained MobileNetV3 Small backbone and trained a binary classification head. Training: 640 images; validation: 160; independent official test subset: 800. Three epochs, CPU, seed 42.

| Epoch | Training loss | Validation loss | Validation accuracy |
|---:|---:|---:|---:|
| 1 | 0.1520 | 0.0647 | 97.50% |
| 2 | 0.0319 | 0.0511 | 98.125% |
| 3 | 0.0148 | 0.0489 | 97.50% |

**Confusion matrix** (rows actual, columns predicted)

| | Cat | Dog |
|---|---:|---:|
| Cat | 245 | 13 |
| Dog | 2 | 540 |

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| Cat | 99.19% | 94.96% | 97.03% |
| Dog | 97.65% | 99.63% | 98.63% |

These are reported local experiment results, not a field benchmark or independently audited evaluation. Re-run training to generate the local metrics artifact. The classifier is closed-set: it cannot establish health, breed or identity.

### Proof-of-concept evidence

| POC | Evidence status |
|---|---|
| 01 · Detection | Local image inference reported |
| 02 · Classification | Training and independent test results reported |
| 03 · Pose | ONNX adapter implemented; inference verification pending |
| 04 · Segmentation | Local masks reported; updated NMS retest pending |
| 05 · Similarity | Same-image and unrelated-image smoke test reported |
| 06 · Weather | Live API response reported |
| 07 · Hotspots | Two clusters on labeled demo data reported |
| 08 · Strands | Actual local tool calls reported; full approval flow pending |

## Engineering quality

[![System integration evidence](https://img.shields.io/badge/Integration_CI-passed-237A57?style=flat-square)](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50511370594)
[![POC evidence](https://img.shields.io/badge/POC_CI-passed-237A57?style=flat-square)](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50511370431)

Linked badges refer to specific successful integration-branch runs, not live deployment health. Automated tests and frontend build do not establish complete browser or model-runtime coverage.

## Technology stack

| Layer | Technology |
|---|---|
| Interface | React, TypeScript, Vite, Leaflet |
| API and persistence | FastAPI, SQLite, WebSockets |
| Computer vision | PyTorch, torchvision, Ultralytics, OpenCV, ONNX Runtime |
| Machine learning | MobileNetV3, cosine similarity, scikit-learn DBSCAN |
| Agent orchestration | AWS Strands Agents, Ollama, Qwen2.5 |
| Environment | Open-Meteo, OpenStreetMap |
| Delivery | GitHub Actions, optional Cloudflare quick tunnel |

Local inference requires no paid AWS API or cloud billing. Internet is needed for initial model downloads and live external services.

## Run locally

**Prerequisites:** Git, Python 3.11, Node.js 22, Ollama, sufficient disk space.

```cmd
git clone https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER.git
cd PAWGUARD-AI-WINTER
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\realtime-requirements.txt
.venv\Scripts\python -m backend.create_admin
start_backend.bat
```

In a second terminal, from the repository root:

```cmd
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. For the agent, run `ollama pull qwen2.5:3b` and ensure Ollama is running. If Windows blocks PyTorch DLLs, install official CPU wheels from https://download.pytorch.org/whl/cpu.

<details><summary><b>Reproduce model experiments and tests</b></summary>

```cmd
.venv\Scripts\python -m pocs.poc01.detect --source dog.jpg
.venv\Scripts\python -m pocs.poc02.train
.venv\Scripts\python -m pocs.poc02.predict dog.jpg
.venv\Scripts\python -m pocs.poc03.pose dog.jpg
.venv\Scripts\python -m pocs.poc04.segment dog.jpg
.venv\Scripts\python -m pytest -q
```

Use a permitted local image instead of dog.jpg. See individual POC directories for matching, weather, clustering and agent commands. Weights and datasets are downloaded separately.

</details>

## Repository map

```text
PAWGUARD-AI-WINTER/
├── backend/        API, authentication, AI and rescue services
├── frontend/       React application
├── pocs/           Eight reproducible AI experiments
├── tests/          Automated tests
├── docs/           Architecture, reviewer guide and brand artwork
├── .github/        CI workflows
└── README.md       Project showcase
```

## Reviewer experience

Read the [architecture and three-minute demo guide](docs/DEMO.md). The optional invitation-gated Cloudflare tunnel is temporary and not production-hardened. Reviewer access must be shared privately; never publish passwords or invitation secrets.

## Responsible AI and limitations

- No veterinary diagnosis, actual rescue dispatch, payments or adoption transfers.
- Exposure rules are illustrative, not clinical risk predictions.
- Similarity is not identity verification; movement is not reliable tracking or health assessment.
- Pose, movement and full public browser workflows still need runtime verification.
- Use fictional community records and permitted images. Public demo security is not independently audited.

## Attribution and disclosure

[Ultralytics](https://github.com/ultralytics/ultralytics) is AGPL-3.0 or commercially licensed; review and comply with applicable distribution and network-use obligations. Datasets: [COCO](https://cocodataset.org/), [Oxford-IIIT Pet](https://www.robots.ox.ac.uk/~vgg/data/pets/), AP-10K. Review model and dataset terms separately. Map attribution must remain visible. [AWS Strands](https://strandsagents.com/) · [Open-Meteo](https://open-meteo.com/).

OpenAI ChatGPT assisted architecture, code, tests, troubleshooting and documentation. Local execution and evidence were supplied by the project developer. Event eligibility and rules must be checked with the organizer.

---

<p align="center"><b>PAWGUARD AI</b><br>Every paw deserves warmth.<br><sub>Built for a more compassionate winter.</sub></p>
