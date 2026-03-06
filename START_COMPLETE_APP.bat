@echo off
echo ========================================
echo Krishi App - Complete Startup
echo ========================================
echo.

echo Step 1: Starting Backend Services...
echo =====================================
call START_ALL_SERVICES.bat
timeout /t 5 /nobreak >nul

echo.
echo Step 2: Fixing Flutter Dependencies...
echo =====================================
cd "android applications"
call flutter pub get
if %errorlevel% neq 0 (
    echo [ERROR] Flutter pub get failed
    pause
    exit /b 1
)

echo.
echo Step 3: Analyzing Code...
echo =====================================
call flutter analyze --no-fatal-infos
if %errorlevel% neq 0 (
    echo [WARNING] Some analysis issues found, but continuing...
)

echo.
echo Step 4: Checking Connected Devices...
echo =====================================
call flutter devices

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Services Running:
echo - PostgreSQL: localhost:5432
echo - ML Service: localhost:8000
echo - Java Backend: localhost:8081
echo - USB GSM Gateway: python gateway_server.py
echo.
echo To run the app:
echo   flutter run
echo.
echo To run on specific device:
echo   flutter run -d [device-id]
echo.
pause
