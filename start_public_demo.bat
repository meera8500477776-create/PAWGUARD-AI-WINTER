@echo off
cd /d "%~dp0"
if not defined PAWGUARD_PUBLIC_KEY (
 echo Set PAWGUARD_PUBLIC_KEY first.
 exit /b 1
)
if not defined PAWGUARD_PUBLIC_ORIGIN (
 echo Set PAWGUARD_PUBLIC_ORIGIN to the exact HTTPS tunnel origin first.
 exit /b 1
)
set "PAWGUARD_DB=outputs/public-demo/demo.db"
set "PAWGUARD_UPLOADS=outputs/public-demo/uploads"
if not exist frontend\dist\index.html (
 echo Build the frontend first.
 exit /b 1
)
.venv\Scripts\python -m backend.create_admin
if errorlevel 1 exit /b 1
.venv\Scripts\python -m uvicorn backend.public_demo:app --host 127.0.0.1 --port 8001 --no-access-log
