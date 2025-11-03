@echo off
title ElectroBot - AI Chatbot
color 0A
echo.
echo ========================================
echo    ElectroBot - AI Chatbot
echo    Starting Server...
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo [2/3] Starting Flask server...
start /B python app.py

echo [3/3] Waiting for server to start...
timeout /t 5 /nobreak >nul

echo.
echo ✅ Server started successfully!
echo ✅ Opening browser...
echo.

start http://127.0.0.1:5000

echo.
echo ========================================
echo    Server is running!
echo    Press Ctrl+C to stop
echo ========================================
echo.

pause
