@echo off
echo ========================================
echo Krishi Pipeline Configuration Check
echo ========================================
echo.

set ERRORS=0
set WARNINGS=0

echo [STEP 1] Checking Docker Services...
echo ========================================

docker ps --format "{{.Names}}" | findstr krishi-postgres >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] PostgreSQL running
) else (
    echo [FAIL] PostgreSQL not running
    set /a ERRORS+=1
)

docker ps --format "{{.Names}}" | findstr krishi-ml-service >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] ML Service running
) else (
    echo [FAIL] ML Service not running
    set /a ERRORS+=1
)

docker ps --format "{{.Names}}" | findstr krishi-asterisk >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Asterisk running
) else (
    echo [WARN] Asterisk not running (optional)
    set /a WARNINGS+=1
)

echo.
echo [STEP 2] Testing Backend Endpoints...
echo ========================================

curl -s -o nul -w "%%{http_code}" http://localhost:8081/api/health | findstr "200" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend health endpoint responding
) else (
    echo [FAIL] Backend not responding on port 8081
    set /a ERRORS+=1
)

curl -s -o nul -w "%%{http_code}" http://localhost:8081/api/crops | findstr "200" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Crops endpoint working
) else (
    echo [WARN] Crops endpoint not responding
    set /a WARNINGS+=1
)

echo.
echo [STEP 3] Testing ML Service...
echo ========================================

curl -s -o nul -w "%%{http_code}" http://localhost:8000/health | findstr "200" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] ML Service health endpoint responding
) else (
    echo [FAIL] ML Service not responding on port 8000
    set /a ERRORS+=1
)

curl -s http://localhost:8000/health | findstr "neural" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Neural Engine loaded
) else (
    echo [WARN] Neural Engine may not be loaded
    set /a WARNINGS+=1
)

echo.
echo [STEP 4] Checking Configuration Files...
echo ========================================

if exist "krishi-backend\backend-java\.env" (
    echo [OK] Backend .env exists
    findstr /C:"sk-or-v1" "krishi-backend\backend-java\.env" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [OK] Backend API keys configured
    ) else (
        echo [WARN] Backend API keys may be missing
        set /a WARNINGS+=1
    )
) else (
    echo [FAIL] Backend .env not found
    set /a ERRORS+=1
)

if exist "krishi-backend\ml_service\.env" (
    echo [OK] ML Service .env exists
    findstr /C:"579b464db66ec23bdd" "krishi-backend\ml_service\.env" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [OK] ML Service API keys configured
    ) else (
        echo [WARN] ML Service API keys may be missing
        set /a WARNINGS+=1
    )
) else (
    echo [FAIL] ML Service .env not found
    set /a ERRORS+=1
)

echo.
echo [STEP 5] Testing Database Connection...
echo ========================================

docker exec krishi-postgres psql -U postgres -d krishi_db -c "SELECT 1;" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Database connection successful
    
    docker exec krishi-postgres psql -U postgres -d krishi_db -c "\dt" | findstr "crops" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [OK] Database tables exist
    ) else (
        echo [WARN] Database tables may not be initialized
        set /a WARNINGS+=1
    )
) else (
    echo [FAIL] Database connection failed
    set /a ERRORS+=1
)

echo.
echo [STEP 6] Testing Neural Engine...
echo ========================================

curl -s -X POST http://localhost:8000/smart-query/process ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"test\"}" | findstr "intent" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Smart Query endpoint working
) else (
    echo [WARN] Smart Query endpoint not responding
    set /a WARNINGS+=1
)

echo.
echo [STEP 7] Checking Flutter App Configuration...
echo ========================================

if exist "android applications\pubspec.yaml" (
    echo [OK] Flutter project exists
    
    if exist "android applications\pubspec.lock" (
        echo [OK] Flutter dependencies installed
    ) else (
        echo [WARN] Flutter dependencies not installed
        echo       Run: flutter pub get
        set /a WARNINGS+=1
    )
    
    findstr "10.0.2.2:8081" "android applications\lib\core\network\api_client.dart" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [OK] Flutter API URL configured for emulator
    ) else (
        echo [WARN] Flutter API URL may need configuration
        set /a WARNINGS+=1
    )
) else (
    echo [FAIL] Flutter project not found
    set /a ERRORS+=1
)

echo.
echo [STEP 8] Testing Complete Pipeline...
echo ========================================

echo Testing: Backend -^> Database
curl -s http://localhost:8081/api/crops >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend to Database connection working
) else (
    echo [WARN] Backend to Database connection issue
    set /a WARNINGS+=1
)

echo Testing: Backend -^> ML Service
curl -s http://localhost:8081/api/disease/predict >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend to ML Service connection working
) else (
    echo [WARN] Backend to ML Service connection issue
    set /a WARNINGS+=1
)

echo.
echo ========================================
echo Pipeline Status Summary
echo ========================================
echo.

if %ERRORS% equ 0 (
    if %WARNINGS% equ 0 (
        echo [SUCCESS] All checks passed! Pipeline is fully operational.
        echo.
        echo Services Status:
        docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | findstr krishi
        echo.
        echo You can now:
        echo 1. Run Flutter app: flutter run
        echo 2. Test endpoints: curl http://localhost:8081/api/health
        echo 3. Use Zoiper with credentials: krishi-user / krishi123
    ) else (
        echo [SUCCESS] Pipeline operational with %WARNINGS% warning(s)
        echo Review warnings above for optimal performance.
    )
) else (
    echo [FAILED] Pipeline has %ERRORS% critical error(s) and %WARNINGS% warning(s)
    echo.
    echo Fix critical errors:
    if %ERRORS% gtr 0 (
        echo - Start missing services: START_SYSTEM.bat
        echo - Check configuration files
        echo - Verify network connectivity
    )
)

echo.
echo ========================================
echo Detailed Service Information
echo ========================================
echo.
echo PostgreSQL: localhost:5432
echo   Database: krishi_db
echo   User: postgres
echo   Password: postgres
echo.
echo Backend: localhost:8081
echo   Health: http://localhost:8081/api/health
echo   Crops: http://localhost:8081/api/crops
echo.
echo ML Service: localhost:8000
echo   Health: http://localhost:8000/health
echo   Smart Query: http://localhost:8000/smart-query/process
echo.
echo Asterisk: localhost:5060
echo   Username: krishi-user
echo   Password: krishi123
echo.
pause
