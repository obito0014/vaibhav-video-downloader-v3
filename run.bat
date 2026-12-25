@echo off
title Vaibhav Downloader Web App
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    py -3.11 -m venv .venv
)

echo Installing/updating Python packages...
".venv\Scripts\python.exe" -m pip install -U pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt

echo.
echo Starting Vaibhav Downloader...
echo Open: http://127.0.0.1:8000
echo.
".venv\Scripts\python.exe" -m uvicorn app:app --host 0.0.0.0 --port 8000
pause
