# Architecture and reviewer demo

```mermaid
flowchart TD
 U[Citizen / reviewer] --> R[React web application]
 R --> F[FastAPI role and session checks]
 F --> D[(SQLite and private uploads)]
 F --> V[Local vision models]
 F --> W[Open-Meteo weather]
 F --> S[AWS Strands + Ollama]
 S --> T[Weather / shelter / proposal tools]
 T --> H[Human approval]
 H --> M[Simulated rescue mission]
 M --> R
```

## Three-minute demonstration
- 0:00–0:25: Explain winter animal welfare and introduce fictional puppy Snowy.
- 0:25–0:55: Upload a permitted animal image, run actual detection and classification, show segmentation if verified.
- 0:55–1:20: Show live weather and transparent screening; show hotspot map using fictional reports.
- 1:20–2:05: Run Strands, inspect actual tool logs, approve a proposal as coordinator; show simulated mission progression.
- 2:05–2:35: Show missing-animal similarity, shelter capacity and community features.
- 2:35–3:00: Show actual classifier metrics and CI, explain limitations and next steps.

Only record features that actually run. Do not substitute mock outputs for real inference.

## Temporary reviewer access
Build frontend with npm run build inside frontend. Start cloudflared tunnel --url http://127.0.0.1:8001. Set PAWGUARD_PUBLIC_ORIGIN to the assigned HTTPS origin and PAWGUARD_PUBLIC_KEY to a fresh random secret (at least 24 characters). Run start_public_demo.bat from the repository root. The isolated demo database requires its own administrator. Share the invitation URL privately; never commit it. Keep laptop, backend, tunnel and Ollama running. Stop the tunnel after review.

## Known gaps
Pose model download/inference and video movement require runtime checks. Similarity is not animal re-identification. Movement is centroid displacement, not reliable tracking or health assessment. Public demo has limited request throttling and is not production security audited. Use fictional records and no personal data. The quick tunnel has no uptime guarantee. No real rescue dispatch or money transfer occurs.


## Verified reviewer checklist — December 20, 2026

The current working branch is `demo/community-ready` (PR #3). On commit `eaceb0847bbdbb6f5e7607298cd5cdf52db7c440`, both GitHub Actions workflows completed successfully:

- [Demo verification: Python tests, backend doctor, frontend build, and Playwright smoke](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50631482902)
- [POC unit tests](https://github.com/meera8500477776-create/PAWGUARD-AI-WINTER/actions/runs/50631482943)

The browser smoke currently covers registration, session persistence across reload, navigation, shelter search API response, coordinator-role protection, admin-authorized demo seeding, a simulated adoption application, and a simulated donation pledge. These checks **do not** verify YOLO image inference, pose/movement model inference, real-time volunteer location devices, public tunnel security, real shelter capacity, emergency response, or actual payments.

### Prepare the local experience

1. Run the backend and frontend as documented in the root README.
2. Create an administrator **with credentials of your own choosing**, rather than using any publicly shared test password.
3. Sign in as administrator, open `/demo`, and click **Prepare demo records**. Seeding is opt-in, idempotent, and does not grant administrator access to other users.
4. Explore the 11 guided steps, creating separate non-privileged accounts as needed for role-based workflows.
5. On the shelter page, use **Real-world animal welfare directory** for external links to public organizations. Directory entries are **not** integrated operational partners; call before visiting. The separate **Simulated capacity and rescue registry** includes fictional geographic and capacity records.
6. Record a demonstration only after manually verifying the particular runtime features shown.

### Verify actual AI and external integrations

- Upload a licensed real animal image and inspect the **actual** scanner result; install model runtime dependencies and weights first.
- Use **Winter intelligence** with internet access and verify the Open-Meteo request response. Weather is not an animal-specific clinical risk assessment.
- Run the Strands agent only if Ollama and its model are running locally; inspect tool execution and coordinator authorization. Agent proposals never dispatch real rescuers.
- Run pose, video movement and segmentation POCs with appropriate files and model weights and report both successes and failures.
- Verify live browser behavior and mobile layout separately. CI smoke tests cover specific journeys, not every screen or device.

### Demonstration data boundaries

The demo fixture generator seeds **five fictional shelters, five fictional adoption listings, and six simulated campaigns**. It does not seed real rescues, verify shelter vacancies, take money, adopt animals, or contact welfare agencies. The directory entries may refer to actual organizations, but this prototype has no operational relationship with them. Keep private contact information and unconsented images out of a public demonstration.

## Branch-specific additions for PR #3

The guided tour at `/demo` now calls the authenticated `/api/demo/readiness` endpoint. It distinguishes backend capability readiness from actual AI inference and from browser-test success. The service records neither fabricated detections nor invented donations.

The Rescue Command map now offers an **optional driving road-network route preview** for a selected simulated report and fictional registered shelter. This preview uses the free public Open Source Routing Machine endpoint and displays the real returned distance and estimated driving time only after a successful response. Unlike the original straight-line dash, the orange route follows a network of roads. This is not live traffic guidance and never dispatches volunteers. The public endpoint has limited availability and usage; coordinates are sent to OSRM, so use only fictional demonstration incidents and never private real rescue locations. If unavailable, the straight-line view remains.

The project remains `₹0`: local models and open-source tools, a public Open-Meteo weather request when initiated, optional OpenStreetMap map tiles, and optional OSRM route preview. Free community endpoints are not production SLAs. All five sample shelters, five adoption scenarios and six campaigns are explicitly fictional.

Reviewer walkthrough: sign in, open `/demo`, prepare seed fixtures as an administrator, inspect the live capability labels, then open each guided feature. Actual scanner and matcher outputs require licensed real photos plus runtime dependencies/weights. None of the generated sample reports has a valid image, so the demo intentionally cannot fake classifier or detection results.

**Merge gate:** do not merge PR #3 until the latest head commit passes Python tests, frontend TypeScript/build and Playwright browser smoke; verify optional model runtime, road-router connectivity and deployment independently before claiming them to be working end-to-end. Playwright records videos of runs, but the video artifact is not proof that untested features work.
