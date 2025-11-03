@echo off
title Create Desktop Shortcut
color 0B
echo.
echo ========================================
echo    Creating Desktop Shortcut
echo ========================================
echo.

set SCRIPT_DIR=%~dp0
set SHORTCUT_PATH=%USERPROFILE%\Desktop\ElectroBot Chatbot.lnk
set TARGET_PATH=%SCRIPT_DIR%RUN_CHATBOT.bat

echo Creating shortcut on Desktop...

powershell -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%SHORTCUT_PATH%'); $s.TargetPath = '%TARGET_PATH%'; $s.WorkingDirectory = '%SCRIPT_DIR%'; $s.Description = 'ElectroBot AI Chatbot - Double click to start'; $s.Save()"

echo.
echo ✅ Desktop shortcut created successfully!
echo ✅ Look for "ElectroBot Chatbot" on your Desktop
echo.
echo You can now:
echo 1. Double-click the desktop icon to start chatbot
echo 2. Server will auto-start and browser will open
echo.
pause
