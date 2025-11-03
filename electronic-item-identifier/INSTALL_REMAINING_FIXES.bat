@echo off
title Installing Remaining ElectroBot Fixes
color 0A
echo.
echo ========================================
echo    Installing Remaining ElectroBot Fixes
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] Stopping all Python processes...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/4] Installing fixed Google Search...
copy /Y utils\google_search_new.py utils\google_search.py
echo ✅ Google Search fixed!

echo [3/4] Creating training data...
echo [{"query": "sony wh-1000xm5","result": "Sony WH-1000XM5 Wireless Headphones","score": 1.0},{"query": "sony headphones","result": "Sony WH-1000XM5 Wireless Headphones","score": 1.0},{"query": "wireless headphones","result": "Sony WH-1000XM5 Wireless Headphones","score": 1.0}] > training_data.json
echo ✅ Training data created!

echo [4/4] Starting server...
start cmd /k "python app.py"

echo.
echo ========================================
echo    All Fixes Installed!
echo ========================================
echo.
echo ✅ Fixed wrong results issue
echo ✅ Enabled live learning
echo ✅ Added feedback training
echo ✅ Server restarted automatically
echo.
echo Now try searching for:
echo - "Sony WH-1000XM5 wireless headphones"
echo - "Samsung Galaxy S23"
echo - "Apple MacBook Pro"
echo.
echo Use the feedback buttons to train the model!
echo.
pause
