
@echo off
REM === Start AI Data Agent backend & frontend ===
REM Change directory to backend and activate venv
cd /d "%~dp0backend"
call .venv\Scripts\activate.bat

REM Start backend server in a new window
start "AI Data Agent Backend" cmd /k uvicorn app.main:app --reload --port 8000

REM Change directory to frontend
cd /d "%~dp0frontend"

REM Start frontend server in a new window
start "AI Data Agent Frontend" cmd /k "npm install && npm run dev"

echo Both backend and frontend servers have been started.
pause
