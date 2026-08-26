@echo off
chcp 65001 > nul
echo =========
echo   GLM-5.2 Web UI Launcher (v4 - with document upload)
echo =========
echo.

set PYTHONIOENCODING=utf-8
set PYTHONLEGACYWINDOWSSTDIO=0

cd /d "%~dp0"

echo [INFO] Checking port 7860...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7860 2^>nul') do (
    echo [INFO] Killing existing process on port 7860...
    taskkill /f /pid %%a > nul 2>&1
)
timeout /t 2 /nobreak > nul

echo [INFO] Starting GLM-5.2 Web UI v4...
echo [INFO] URL: http://localhost:7860
echo [INFO] Press Ctrl+C to stop
echo.

python web_ui_v4.py

pause
