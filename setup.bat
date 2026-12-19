@echo off
py -3.11 -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
.venv\Scripts\python -m pytest -q
