# Authenticated local prototype
Run from repository root:
```cmd
.venv\Scripts\python -m pip install -r backend\requirements.txt
.venv\Scripts\python -m backend.create_admin
.venv\Scripts\python -m uvicorn backend.secure:app --host 127.0.0.1 --port 8000
```
Use /docs to register citizen, login and authorize with bearer token. Administrator can change roles. Scrypt password hashes, SHA-256 session token digests, one-hour expiration, revocation on logout and role changes. Use secure entry point, not legacy backend.main:app. Local prototype only: no rate limiting, email verification, password recovery, TLS, per-report ownership, audit actor tracking or public deployment hardening yet. Volunteer and shelter-manager permissions are reserved for later modules. Tests written but not executed.
