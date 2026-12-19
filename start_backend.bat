@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.11 -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r backend\core-requirements.txt
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m backend.doctor
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m uvicorn backend.analytics_app:app --host 127.0.0.1 --port 8000
