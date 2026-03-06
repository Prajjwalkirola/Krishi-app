@echo off
echo ============================================================
echo KRISHI COMPLETE SYSTEM STARTUP
echo ============================================================

cd /d d:\project

echo.
echo [STEP 1/6] Checking Docker Desktop...
docker ps >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Desktop is not running
    echo Please start Docker Desktop and try again
    pause
    exit /b 1
)
echo [OK] Docker Desktop is running

echo.
echo [STEP 2/6] Starting PostgreSQL Database...
docker start krishi-postgres 2>nul
if errorlevel 1 (
    echo Starting new PostgreSQL container...
    docker run -d --name krishi-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=krishi_db -p 5432:5432 postgres:15
)
timeout /t 5 >nul
echo [OK] PostgreSQL started on port 5432

echo.
echo [STEP 3/6] Starting ML Service...
docker start krishi-ml-service 2>nul
if errorlevel 1 (
    echo Building and starting ML Service container...
    cd krishi-backend\ml_service
    docker build -t krishi-ml-service .
    docker run -d --name krishi-ml-service -p 8000:8000 --env-file .env krishi-ml-service
    cd ..\..
)
timeout /t 10 >nul
echo [OK] ML Service started on port 8000

echo.
echo [STEP 4/6] Starting Backend Service...
cd krishi-backend\backend-java
echo Starting Spring Boot backend on port 8081...
start "KRISHI Backend" cmd /k "mvnw.cmd spring-boot:run"
timeout /t 15 >nul
echo [OK] Backend service starting

echo.
echo [STEP 5/6] Starting USB GSM Gateway...
cd /d d:\project
python gateway_server.py --check
if errorlevel 1 (
    echo [WARN] USB GSM Gateway preflight failed. Gateway process not launched.
) else (
    start "USB GSM Gateway" cmd /k "python gateway_server.py"
    timeout /t 3 >nul
    echo [OK] USB GSM Gateway process launched
)

echo.
echo [STEP 6/6] System Health Check...
timeout /t 5 >nul

echo.
echo Checking services...
docker ps | findstr krishi-postgres >nul 2>&1 && echo [OK] PostgreSQL: RUNNING || echo [WARN] PostgreSQL: CHECK LOGS
curl -s http://localhost:8000/health >nul 2>&1 && echo [OK] ML Service: RUNNING || echo [WARN] ML Service: CHECK LOGS
curl -s http://localhost:8081/actuator/health >nul 2>&1 && echo [OK] Backend: RUNNING || echo [WARN] Backend: STARTING
adb devices | findstr /R "device$" >nul 2>&1 && echo [OK] Android USB device detected || echo [WARN] No Android device detected

echo.
echo ============================================================
echo SYSTEM STARTUP COMPLETE
echo ============================================================
echo.
echo Service URLs:
echo   PostgreSQL:  localhost:5432
echo   ML Service:  http://localhost:8000
echo   Backend:     http://localhost:8081
echo   GSM Gateway: python gateway_server.py
echo.
echo Health Checks:
echo   ML Service:  http://localhost:8000/health
echo   Backend:     http://localhost:8081/actuator/health
echo   USB Device:  adb devices
echo.
echo Next Steps:
echo   1. Wait 30 seconds for backend to fully start
echo   2. Verify phone USB debugging permission is allowed
echo   3. Place a test call to SIM in connected Android phone
echo.
pause
