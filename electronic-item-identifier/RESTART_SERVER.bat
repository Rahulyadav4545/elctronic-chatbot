@echo off
title Restarting ElectroBot Server
color 0C
echo.
echo ========================================
echo    RESTARTING SERVER...
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Stopping all Python processes...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/2] Starting fresh server...
call venv\Scripts\activate.bat
start cmd /k "python app.py"

echo.
echo ✅ Server restarted!
echo ✅ Check the new window for server logs
echo.
pause
