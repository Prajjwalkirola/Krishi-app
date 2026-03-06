@echo off
echo ========================================
echo Krishi Complete System Startup
echo ========================================
echo.

echo [1/4] Stopping old Docker backend containers...
docker stop krishi-backend-java-1 krishi-backend-java-2 krishi-gateway krishi-eureka-server 2>nul

echo.
echo [2/4] Starting PostgreSQL...
docker start krishi-postgres
timeout /t 3 /nobreak >nul

echo.
echo [3/4] Starting ML Service...
docker start krishi-ml-service
timeout /t 3 /nobreak >nul

echo.
echo [4/4] Starting Java Backend and USB GSM Gateway...
start "Krishi Backend" cmd /k "cd /d d:\project\krishi-backend\backend-java && mvnw.cmd spring-boot:run -DskipTests"
timeout /t 8 /nobreak >nul
python d:\project\gateway_server.py --check
if %errorlevel% neq 0 (
    echo [WARN] USB GSM preflight failed. Gateway not started.
    echo Run START_USB_GSM_GATEWAY.bat after fixing USB authorization/backend.
) else (
    start "USB GSM Gateway" cmd /k "cd /d d:\project && python gateway_server.py"
)

echo.
echo ========================================
echo Startup Complete!
echo ========================================
echo.
echo Services:
echo - PostgreSQL: localhost:5432 (Docker)
echo - ML Service: localhost:8000 (Docker)
echo - Backend: localhost:8081 (Direct)
echo - USB GSM Gateway: python gateway_server.py
echo.
echo Wait 40 seconds for backend to fully start...
echo Then run: TEST_BACKEND.bat
echo.
echo Manual checks:
echo   curl http://localhost:8081/api/health
echo   curl http://localhost:8000/health
echo   adb devices
echo.
pause
