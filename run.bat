@echo off
setlocal
title JARVIS GESTURE CORE

echo ===================================================
echo   J.A.R.V.I.S. GESTURE CORE - System Startup
echo ===================================================

:: 1. Check for Python
python --version
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    pause
    exit /b
)

:: 2. Setup Virtual Environment
if not exist .venv (
    echo [SYSTEM] Creating virtual environment...
    python -m venv .venv
)

:: 3. Activate and Install Dependencies
echo [SYSTEM] Activating environment...
call .venv\Scripts\activate

echo [SYSTEM] Upgrading pip...
python -m pip install --upgrade pip -q

echo [SYSTEM] Installing dependencies from official PyPI...
echo (Warning: If your network is slow, this might take 5-10 minutes. Please let it run.)
pip install -r requirements.txt --default-timeout=1000 --prefer-binary

if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies. Check your internet connection.
    pause
    exit /b
)

:: 4. Launch Backend
echo [SYSTEM] Starting FastAPI backend...
set PYTHONPATH=%CD%
start "" /B python -m uvicorn backend.app:app --host 127.0.0.1 --port 8765

:: 5. Wait for server to spin up
timeout /t 3 /nobreak >nul

:: 6. Launch Browser in App Mode
set CHROME="C:\Program Files\Google\Chrome\Application\chrome.exe"
set EDGE="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

if exist %CHROME% (
    start "" %CHROME% --app=http://127.0.0.1:8765 --start-fullscreen
) else if exist %EDGE% (
    start "" %EDGE% --app=http://127.0.0.1:8765 --start-fullscreen
) else (
    start "" http://127.0.0.1:8765
)

echo.
echo [SUCCESS] JARVIS is running.
pause >nul