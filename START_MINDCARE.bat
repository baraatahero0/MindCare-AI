@echo off
REM ============================================================
REM   MindCare - One-Click Launcher
REM   Double-click this file to start the whole system.
REM   It opens two windows (Backend + Frontend) and your browser.
REM ============================================================

title MindCare Launcher
cd /d "%~dp0"

echo.
echo   ============================================
echo      Starting MindCare Mental Wellness App
echo   ============================================
echo.

REM --- Safety check: make sure the model file exists ---
if not exist "backend\best_bert_lstm_masked_mean_state.pt" (
    echo   [ERROR] Model file "backend\best_bert_lstm_masked_mean_state.pt" not found.
    echo   Make sure you are running this from the project folder.
    echo.
    pause
    exit /b 1
)

REM --- Reminder about the GPT key ---
if not exist "backend\.env" (
    echo   [NOTE] No .env file found.
    echo   GPT replies will use the built-in fallback unless an
    echo   OPENAI_API_KEY is set in your environment or in a backend\.env file.
    echo   ^(See backend\.env.example for how to add one.^)
    echo.
)

echo   Launching backend  (FastAPI, port 8002)...
start "MindCare Backend" cmd /k "cd backend && ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8002"

echo   Launching frontend (React/Vite, port 5173)...
start "MindCare Frontend" cmd /k "cd /d frontend && npm run dev"

echo.
echo   Waiting for the servers to start up...
timeout /t 12 /nobreak >nul

echo   Opening the app in your browser...
start "" http://localhost:5173

echo.
echo   ============================================
echo      MindCare is running!
echo.
echo      App:      http://localhost:5173
echo      API:      http://127.0.0.1:8002
echo      API docs: http://127.0.0.1:8002/docs
echo.
echo      To STOP the app, close the two windows
echo      titled "MindCare Backend" and "MindCare Frontend".
echo   ============================================
echo.
pause
