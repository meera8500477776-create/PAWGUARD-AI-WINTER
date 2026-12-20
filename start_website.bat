@echo off
setlocal
cd /d "%~dp0"
where npm >nul 2>&1 || goto fail
if not exist .venv\Scripts\python.exe (
  py -3.11 -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu || goto fail
.venv\Scripts\python.exe -m pip install -r backend\core-requirements.txt -r backend\ai-requirements.txt || goto fail
pushd frontend
call npm install || (popd & goto fail)
call npm run build || (popd & goto fail)
popd
.venv\Scripts\python.exe -m backend.doctor || goto fail
powershell -NoProfile -Command "if ((Get-NetTCPConnection -LocalPort 8000,5173 -State Listen -ErrorAction SilentlyContinue)) { exit 1 }" || (
  echo Port 8000 or 5173 is already in use. Close the existing server first.
  goto fail
)
start "PAWGUARD Backend" /D "%~dp0" "%~dp0.venv\Scripts\python.exe" -m uvicorn backend.analytics_app:app --host 127.0.0.1 --port 8000
powershell -NoProfile -Command "for($i=0;$i -lt 30;$i++){try{if((Invoke-RestMethod http://127.0.0.1:8000/health -TimeoutSec 2).status -eq 'ok'){exit 0}}catch{};Start-Sleep -Seconds 1};exit 1" || goto fail
start "PAWGUARD Frontend" /D "%~dp0frontend" cmd /k "npm run dev -- --host 127.0.0.1 --port 5173 --strictPort"
powershell -NoProfile -Command "for($i=0;$i -lt 30;$i++){try{if((Invoke-WebRequest http://127.0.0.1:5173/ -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200){exit 0}}catch{};Start-Sleep -Seconds 1};exit 1" || goto fail
start "" "http://127.0.0.1:5173/demo"
echo Website ready. Keep both server windows open.
exit /b 0
:fail
echo Startup failed. Review the error above. No running process was forcibly stopped.
pause
exit /b 1
