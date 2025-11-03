@echo off
title Electronic Item Identifier - Complete Setup
color 0B
echo.
echo ==========================================
echo    Electronic Item Identifier
echo    Complete Setup and Launch
echo ==========================================
echo.

cd /d "%~dp0"

echo [1/4] Checking virtual environment...
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing/Updating dependencies...
pip install -r requirements.txt

echo [4/4] Starting the chatbot...
echo.
echo ✅ Server starting at: http://127.0.0.1:5000
echo ✅ Opening in browser automatically...
echo ✅ Press Ctrl+C to stop
echo.

timeout /t 3 /nobreak >nul
start http://127.0.0.1:5000

python app.py

pause
