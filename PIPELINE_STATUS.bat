@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo KRISHI PIPELINE STATUS DASHBOARD
echo ============================================================
echo.

:: Check Docker
echo [DOCKER STATUS]
docker ps >nul 2>&1
if errorlevel 1 (
    echo ✗ Docker Desktop: NOT RUNNING
    echo   Action: Start Docker Desktop
) else (
    echo ✓ Docker Desktop: RUNNING
    
    :: Check containers
    for %%c in (krishi-postgres krishi-ml-service krishi-asterisk) do (
        docker ps --filter "name=%%c" --format "{{.Names}}" | findstr "%%c" >nul
        if errorlevel 1 (
            echo   ✗ %%c: STOPPED
        ) else (
            echo   ✓ %%c: RUNNING
        )
    )
)

echo.
echo [SERVICE ENDPOINTS]

:: Check PostgreSQL
netstat -an | findstr ":5432" | findstr "LISTENING" >nul
if errorlevel 1 (
    echo ✗ PostgreSQL: NOT LISTENING on port 5432
) else (
    echo ✓ PostgreSQL: LISTENING on port 5432
)

:: Check ML Service
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ✗ ML Service: NOT RESPONDING on port 8000
) else (
    echo ✓ ML Service: RESPONDING on port 8000
)

:: Check Backend
curl -s http://localhost:8081/actuator/health >nul 2>&1
if errorlevel 1 (
    echo ✗ Backend: NOT RESPONDING on port 8081
) else (
    echo ✓ Backend: RESPONDING on port 8081
)

:: Check Asterisk
netstat -an | findstr ":5060" | findstr "LISTENING" >nul
if errorlevel 1 (
    echo ✗ Asterisk: NOT LISTENING on port 5060
) else (
    echo ✓ Asterisk: LISTENING on port 5060
)

echo.
echo [CONFIGURATION FILES]

:: Check ML Service .env
if exist "krishi-backend\ml_service\.env" (
    echo ✓ ML Service .env: EXISTS
) else (
    echo ✗ ML Service .env: MISSING
)

:: Check Backend .env
if exist "krishi-backend\backend-java\.env" (
    echo ✓ Backend .env: EXISTS
) else (
    echo ✗ Backend .env: MISSING
)

:: Check Asterisk configs
if exist "asterisk\config\sip.conf" (
    echo ✓ Asterisk sip.conf: EXISTS
) else (
    echo ✗ Asterisk sip.conf: MISSING
)

echo.
echo [PIPELINE COMPONENTS]

cd krishi-backend\ml_service

:: Check pipeline files
for %%f in (pipelines\disease_pipeline.py pipelines\soil_pipeline.py pipelines\weather_pipeline.py pipelines\yield_pipeline.py pipelines\orchestrator.py) do (
    if exist "%%f" (
        echo ✓ %%f
    ) else (
        echo ✗ %%f: MISSING
    )
)

:: Check neural engine
if exist "core\neural_engine.py" (
    echo ✓ core\neural_engine.py
) else (
    echo ✗ core\neural_engine.py: MISSING
)

cd ..\..

echo.
echo [QUICK ACTIONS]
echo   1. Start all services:     START_COMPLETE_SYSTEM.bat
echo   2. Test ML pipelines:      cd krishi-backend\ml_service ^&^& python test_pipeline.py
echo   3. Validate pipeline:      cd krishi-backend\ml_service ^&^& python validate_pipeline.py
echo   4. Check endpoints:        TEST_ENDPOINTS.bat
echo   5. View this status:       PIPELINE_STATUS.bat
echo.

pause
