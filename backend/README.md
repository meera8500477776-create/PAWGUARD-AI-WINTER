# Backend foundation
Local demo only. Do not expose publicly: shared token is not user authentication or role-based authorization. Use fictional reports only.
From repo root in CMD:
```cmd
.venv\Scripts\python -m pip install -r backend\requirements.txt
set PAWGUARD_DEMO_TOKEN=local-demo-change-me
.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000/docs and supply x-demo-token for protected endpoints. SQLite persists reports and missions. One mission per report prevents duplicate proposals. Decisions are atomic and hash checked. No dispatch. User accounts, RBAC, uploads, WebSockets and remaining POC integrations are pending. Tests not yet executed.
