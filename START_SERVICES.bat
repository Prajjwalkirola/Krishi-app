@echo off
REM Krishi App - Quick Start Script
REM This script starts all services needed for the Krishi App

echo.
echo ========================================
echo    KRISHI APP - QUICK START SCRIPT
echo ========================================
echo.

setlocal enabledelayedexpansion

REM Check if required tools are installed
echo Checking for required tools...
where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

where java >nul 2>nul
if errorlevel 1 (
    echo ERROR: Java is not installed or not in PATH
    echo Please install Java 17+ and try again
    pause
    exit /b 1
)

where flutter >nul 2>nul
if errorlevel 1 (
    echo ERROR: Flutter is not installed or not in PATH
    echo Please install Flutter and try again
    pause
    exit /b 1
)

echo [OK] All tools are installed
echo.

REM Get user input
echo Select services to start:
echo 1) Start ML Service only
echo 2) Start Backend Service only
echo 3) Start Both Services
echo 4) Run Integration Tests
echo 5) Start Flutter App
echo 6) Start Everything (ML + Backend + Tests + App)
echo 0) Exit
echo.

set /p choice="Enter your choice (0-6): "

if "%choice%"=="0" goto end
if "%choice%"=="1" goto ml_only
if "%choice%"=="2" goto backend_only
if "%choice%"=="3" goto both
if "%choice%"=="4" goto tests
if "%choice%"=="5" goto flutter
if "%choice%"=="6" goto all

echo Invalid choice!
goto end

:ml_only
echo.
echo Starting ML Service...
echo ========================================
cd /d "d:\project\krishi-backend\ml_service"
if exist requirements.txt (
    echo Installing Python dependencies...
    python -m pip install -q -r requirements.txt
)
echo Starting FastAPI server on http://localhost:8000
python app.py
goto end

:backend_only
echo.
echo Starting Backend Service...
echo ========================================
cd /d "d:\project\krishi-backend\backend-java"
echo Starting Spring Boot server on http://localhost:8081
call mvnw.cmd -DskipTests spring-boot:run
goto end

:both
echo.
echo Starting ML Service in background...
echo ========================================
start "ML Service" cmd /k "cd /d d:\project\krishi-backend\ml_service && python app.py"
timeout /t 3 /nobreak

echo.
echo Starting Backend Service...
echo ========================================
cd /d "d:\project\krishi-backend\backend-java"
call mvnw.cmd -DskipTests spring-boot:run
goto end

:tests
echo.
echo Running Integration Tests...
echo ========================================
cd /d "d:\project"
python integration_test_suite.py
goto end

:flutter
echo.
echo Starting Flutter App...
echo ========================================
cd /d "d:\project\android applications"
flutter pub get
flutter run
goto end

:all
echo.
echo Starting all services...
echo ========================================

REM Start ML Service
echo.
echo [1/3] Starting ML Service...
start "ML Service" cmd /k "cd /d d:\project\krishi-backend\ml_service && python -m pip install -q -r requirements.txt && python app.py"
timeout /t 5

REM Start Backend Service
echo.
echo [2/3] Starting Backend Service...
start "Backend Service" cmd /k "cd /d d:\project\krishi-backend\backend-java && mvnw.cmd -DskipTests spring-boot:run"
timeout /t 10

REM Run tests
echo.
echo [3/3] Running Integration Tests...
timeout /t 5
cd /d "d:\project"
python integration_test_suite.py

echo.
echo All services are starting...
echo.
echo Service Status:
echo - ML Service: http://localhost:8000
echo - Backend Service: http://localhost:8081
echo - Android Emulator URLs:
echo   - Backend: http://10.0.2.2:8081
echo   - ML Service: http://10.0.2.2:8000
echo.
echo Press any key to continue...
pause

REM Start Flutter app
echo.
echo Starting Flutter App...
echo ========================================
cd /d "d:\project\android applications"
flutter pub get
flutter run

:end
echo.
echo ========================================
echo    Script completed
echo ========================================
echo.
pause
exit /b 0
