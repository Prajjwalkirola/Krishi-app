@echo off
echo ========================================
echo Krishi Pipeline Validation
echo ========================================
echo.

set ERRORS=0

echo [1/8] Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] Docker not installed
    set /a ERRORS+=1
) else (
    echo [PASS] Docker installed
)

echo.
echo [2/8] Checking PostgreSQL...
docker ps | findstr krishi-postgres >nul 2>&1
if %errorlevel% neq 0 (
    echo [FAIL] PostgreSQL not running
    set /a ERRORS+=1
) else (
    echo [PASS] PostgreSQL running
)

echo.
echo [3/8] Checking Asterisk...
docker ps | findstr krishi-asterisk >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] Asterisk not running (optional)
) else (
    echo [PASS] Asterisk running
)

echo.
echo [4/8] Checking Backend .env...
if exist "krishi-backend\backend-java\.env" (
    findstr /C:"sk-or-v1" "krishi-backend\backend-java\.env" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [PASS] Backend .env configured with API keys
    ) else (
        echo [WARN] Backend .env exists but API keys may be missing
    )
) else (
    echo [FAIL] Backend .env not found
    set /a ERRORS+=1
)

echo.
echo [5/8] Checking ML Service .env...
if exist "krishi-backend\ml_service\.env" (
    findstr /C:"579b464db66ec23bdd" "krishi-backend\ml_service\.env" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [PASS] ML Service .env configured with API keys
    ) else (
        echo [WARN] ML Service .env exists but API keys may be missing
    )
) else (
    echo [FAIL] ML Service .env not found
    set /a ERRORS+=1
)

echo.
echo [6/8] Checking Backend Health...
curl -s http://localhost:8081/api/health >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] Backend not responding (may not be started)
) else (
    echo [PASS] Backend responding
)

echo.
echo [7/8] Checking ML Service Health...
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] ML Service not responding (may not be started)
) else (
    echo [PASS] ML Service responding
)

echo.
echo [8/8] Checking Flutter Dependencies...
cd "android applications"
if exist "pubspec.lock" (
    echo [PASS] Flutter dependencies installed
) else (
    echo [WARN] Flutter dependencies not installed
    echo Run: flutter pub get
)
cd ..

echo.
echo ========================================
echo Validation Summary
echo ========================================
echo.

if %ERRORS% equ 0 (
    echo [SUCCESS] All critical checks passed!
    echo Pipeline is properly configured.
    echo.
    echo You can now run: START_COMPLETE_APP.bat
) else (
    echo [FAILED] %ERRORS% critical error(s) found
    echo Please fix the errors above before proceeding.
)

echo.
pause
