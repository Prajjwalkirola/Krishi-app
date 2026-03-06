@echo off
echo ============================================================
echo KRISHI PIPELINE - FINAL DEPLOYMENT CHECKLIST
echo ============================================================
echo.

set PASS=0
set FAIL=0

echo [1/10] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python not found
    set /a FAIL+=1
) else (
    echo ✓ Python installed
    set /a PASS+=1
)

echo.
echo [2/10] Checking Docker Desktop...
docker ps >nul 2>&1
if errorlevel 1 (
    echo ✗ Docker Desktop not running
    set /a FAIL+=1
) else (
    echo ✓ Docker Desktop running
    set /a PASS+=1
)

echo.
echo [3/10] Checking ML Service files...
cd /d d:\project\krishi-backend\ml_service
if exist "pipelines\orchestrator.py" (
    echo ✓ Pipeline orchestrator exists
    set /a PASS+=1
) else (
    echo ✗ Pipeline orchestrator missing
    set /a FAIL+=1
)

echo.
echo [4/10] Checking schemas alignment...
if exist "schemas\disease_schema.py" (
    findstr "disease_detected" schemas\disease_schema.py >nul
    if errorlevel 1 (
        echo ✗ Disease schema not aligned
        set /a FAIL+=1
    ) else (
        echo ✓ Schemas aligned
        set /a PASS+=1
    )
) else (
    echo ✗ Schema files missing
    set /a FAIL+=1
)

echo.
echo [5/10] Checking neural engine...
if exist "core\neural_engine.py" (
    echo ✓ Neural engine exists
    set /a PASS+=1
) else (
    echo ✗ Neural engine missing
    set /a FAIL+=1
)

echo.
echo [6/10] Checking environment configuration...
if exist ".env" (
    echo ✓ .env file exists
    set /a PASS+=1
) else (
    echo ✗ .env file missing
    set /a FAIL+=1
)

echo.
echo [7/10] Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo ✗ FastAPI not installed
    set /a FAIL+=1
) else (
    echo ✓ FastAPI installed
    set /a PASS+=1
)

echo.
echo [8/10] Checking PostgreSQL...
docker ps --filter "name=krishi-postgres" --format "{{.Names}}" | findstr "krishi-postgres" >nul
if errorlevel 1 (
    echo ✗ PostgreSQL not running
    set /a FAIL+=1
) else (
    echo ✓ PostgreSQL running
    set /a PASS+=1
)

echo.
echo [9/10] Checking backend configuration...
cd ..\backend-java
if exist ".env" (
    echo ✓ Backend .env exists
    set /a PASS+=1
) else (
    echo ✗ Backend .env missing
    set /a FAIL+=1
)

echo.
echo [10/10] Checking Asterisk configuration...
cd ..\..\asterisk\config
if exist "sip.conf" (
    echo ✓ Asterisk configured
    set /a PASS+=1
) else (
    echo ✗ Asterisk config missing
    set /a FAIL+=1
)

cd ..\..\

echo.
echo ============================================================
echo DEPLOYMENT CHECKLIST RESULTS
echo ============================================================
echo Passed: %PASS%/10
echo Failed: %FAIL%/10
echo.

if %FAIL% EQU 0 (
    echo ✓ ALL CHECKS PASSED - READY FOR DEPLOYMENT
    echo.
    echo Next steps:
    echo   1. Run: START_COMPLETE_SYSTEM.bat
    echo   2. Test: cd krishi-backend\ml_service ^&^& python test_pipeline.py
    echo   3. Deploy: cd "android applications" ^&^& flutter run
    echo.
) else (
    echo ✗ DEPLOYMENT BLOCKED - Fix %FAIL% issue(s)
    echo.
    echo Common fixes:
    if %FAIL% GTR 5 (
        echo   - Start Docker Desktop
        echo   - Run: pip install -r krishi-backend\ml_service\requirements.txt
        echo   - Create .env files from .env.example
    )
    echo.
)

pause
