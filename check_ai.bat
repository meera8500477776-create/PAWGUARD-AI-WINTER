@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe exit /b 1
.venv\Scripts\python.exe -m backend.ai_doctor %*
exit /b %errorlevel%
