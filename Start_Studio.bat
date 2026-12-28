@echo off
cd /d "%~dp0"
title Quran Reels Studio Launcher

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if %errorlevel% neq 0 (
    echo Starting Quran Reels Studio Local Bridge Server...
    start "Quran Reels Studio Server" cmd /k "cd /d "%~dp0" && python local_bridge.py"
    timeout /t 2 /nobreak >nul
) else (
    echo Local Bridge Server is already running on port 8000.
)

start "" "http://localhost:8000"
exit
