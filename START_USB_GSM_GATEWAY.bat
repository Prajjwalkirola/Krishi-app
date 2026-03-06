@echo off
setlocal
cd /d d:\project

echo ========================================
echo Starting USB GSM Gateway (Python 3.11)
echo ========================================
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0ONE_COMMAND_GSM_311.ps1"
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" (
    echo.
    echo [FAIL] Gateway startup failed with exit code %EXIT_CODE%.
    echo Check the error above and rerun.
    pause
)

exit /b %EXIT_CODE%
