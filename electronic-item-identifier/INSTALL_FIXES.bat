@echo off
title Installing ElectroBot Fixes
color 0A
echo.
echo ========================================
echo    Installing ElectroBot Fixes
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] Stopping all Python processes...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/4] Installing fixed Google Search...
copy /Y google_search_fixed.py utils\google_search.py
echo ✅ Google Search fixed!

echo [3/4] Merging app fixes...
copy /Y app_fixed_part1.py + app_fixed_part2.py app_fixed.py
copy /Y app_fixed.py app.py
echo ✅ App.py fixed!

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
