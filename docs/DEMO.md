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
