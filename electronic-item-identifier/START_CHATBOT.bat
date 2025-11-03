@echo off
title Electronic Item Identifier - AI Chatbot
color 0A
echo.
echo ========================================
echo    Electronic Item Identifier
echo    AI-Powered Chatbot Starting...
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo [2/3] Starting Flask server...
echo.
echo ✅ Server will start at: http://127.0.0.1:5000
echo ✅ Press Ctrl+C to stop the server
echo ✅ Close this window to stop the server
echo.

python app.py

pause
