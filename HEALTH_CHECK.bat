@echo off
echo ========================================
echo Krishi System Health Check
echo ========================================
echo.

echo [1/6] Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] Docker not installed
) else (
    echo [OK] Docker installed
)

echo.
echo [2/6] Checking PostgreSQL...
docker ps | findstr krishi-postgres >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] PostgreSQL not running
    echo Run: docker start krishi-postgres
) else (
    echo [OK] PostgreSQL running
)

echo.
echo [3/6] Checking ML Service...
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] ML Service not reachable
    echo Run: docker start krishi-ml-service
) else (
    echo [OK] ML Service reachable
)

echo.
echo [4/6] Checking Java Backend...
curl -s http://localhost:8081/actuator/health >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] Backend not reachable
    echo Run: START_SYSTEM.bat
) else (
    echo [OK] Backend reachable
)

echo.
echo [5/6] Checking Python + Gateway Script...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] Python not installed
) else (
    echo [OK] Python installed
    if exist "gateway_server.py" (
        echo [OK] gateway_server.py found
    ) else (
        echo [FAIL] gateway_server.py missing
    )
)

echo.
echo [6/6] Checking Android USB ADB...
adb devices | findstr /R "device$" >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] No ADB device detected
    echo Check USB cable, USB debugging, and RSA authorization prompt on phone.
) else (
    echo [OK] Android device detected via ADB
)

echo.
echo ========================================
echo Health Check Complete
echo ========================================
echo.
echo Next Steps:
echo 1. Start all services: START_COMPLETE_SYSTEM.bat
echo 2. Verify backend endpoint: POST /voice/process-query
echo 3. Run gateway: python gateway_server.py
echo.
pause
