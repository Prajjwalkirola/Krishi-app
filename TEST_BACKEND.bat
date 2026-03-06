@echo off
echo ========================================
echo Testing Krishi Backend + GSM Gateway Prerequisites
echo ========================================
echo.

echo Waiting 35 seconds for backend to start...
timeout /t 35 /nobreak >nul

echo.
echo [1/6] Testing Backend Health...
curl -s http://localhost:8081/api/health
if %errorlevel% equ 0 (
    echo [PASS] Backend responding
) else (
    echo [FAIL] Backend not responding
)

echo.
echo [2/6] Testing ML Service...
curl -s http://localhost:8000/health
if %errorlevel% equ 0 (
    echo [PASS] ML Service responding
) else (
    echo [FAIL] ML Service not responding
)

echo.
echo [3/6] Testing Farmer Query Endpoint...
curl -s -X POST http://localhost:8000/farmer-query -H "Content-Type: application/json" -d "{\"query\":\"गेहूं में जंग रोग का उपचार\",\"language\":\"hi\"}"
if %errorlevel% equ 0 (
    echo [PASS] Farmer query endpoint responding
) else (
    echo [FAIL] Farmer query endpoint failed
)

echo.
echo [4/6] Testing Database...
docker exec krishi-postgres psql -U postgres -d krishi_db -c "SELECT 1;" >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Database connected
) else (
    echo [FAIL] Database connection failed
)

echo.
echo [5/6] Testing ADB Device...
adb devices | findstr /R "device$" >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Android device detected
) else (
    echo [FAIL] Android device not detected
)

echo.
echo [6/6] Checking Gateway Script...
if exist "gateway_server.py" (
    echo [PASS] gateway_server.py present
) else (
    echo [FAIL] gateway_server.py missing
)

echo.
echo ========================================
echo Test Complete
echo ========================================
echo.
echo Services Status:
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
echo.
pause
