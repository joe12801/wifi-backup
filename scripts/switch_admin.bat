@echo off
chcp 437 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0switch_winusb.ps1"
echo.
echo ============================================
echo  Done. You can close this window.
echo ============================================
pause
