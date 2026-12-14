@echo off
chcp 65001 >nul
echo SIMOri for After Effects 설치
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
