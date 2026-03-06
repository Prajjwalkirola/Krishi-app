@echo off
echo ========================================
echo Starting Krishi Backend Services
echo ========================================
echo.

echo [1/4] Starting PostgreSQL...
docker start krishi-postgres 2>nul || docker run -d --name krishi-postgres -e POSTGRES_DB=krishi_db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15-alpine
timeout /t 3 /nobreak >nul

echo [2/4] Starting ML Service...
start "ML Service" cmd /k "cd /d d:\project\krishi-backend\ml_service && uvicorn app:app --host 0.0.0.0 --port 8000"
timeout /t 2 /nobreak >nul

echo [3/4] Starting Java Backend...
start "Java Backend" cmd /k "cd /d d:\project\krishi-backend\backend-java && mvnw.cmd spring-boot:run -DskipTests"
timeout /t 6 /nobreak >nul

echo [4/4] Starting USB GSM Gateway...
python d:\project\gateway_server.py --check
if %errorlevel% neq 0 (
    echo [WARN] USB GSM preflight failed. Gateway not started.
    echo Run START_USB_GSM_GATEWAY.bat after fixing USB authorization/backend.
) else (
    start "USB GSM Gateway" cmd /k "cd /d d:\project && python gateway_server.py"
)

echo.
echo ========================================
echo All services started!
echo ========================================
echo PostgreSQL: localhost:5432
echo ML Service: localhost:8000
echo Java Backend: localhost:8081
echo USB GSM Gateway: python gateway_server.py
echo.
echo Press any key to exit...
pause >nul
