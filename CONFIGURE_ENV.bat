@echo off
echo ========================================
echo Krishi Environment Configuration
echo ========================================
echo.

echo Checking environment files...
echo.

REM Check backend .env
if exist "krishi-backend\backend-java\.env" (
    echo [OK] Backend .env exists
) else (
    echo [MISSING] Backend .env not found
    echo Creating from template...
    copy "krishi-backend\backend-java\.env.example" "krishi-backend\backend-java\.env" >nul 2>&1
)

REM Check ML service .env
if exist "krishi-backend\ml_service\.env" (
    echo [OK] ML Service .env exists
) else (
    echo [MISSING] ML Service .env not found
    echo Creating from template...
    copy "krishi-backend\ml_service\.env.example" "krishi-backend\ml_service\.env" >nul 2>&1
)

echo.
echo ========================================
echo Environment Configuration Summary
echo ========================================
echo.

echo Backend Configuration:
echo ----------------------
type "krishi-backend\backend-java\.env" | findstr /V "^#" | findstr /V "^$"

echo.
echo ML Service Configuration:
echo ------------------------
type "krishi-backend\ml_service\.env" | findstr /V "^#" | findstr /V "^$"

echo.
echo ========================================
echo Configuration Status
echo ========================================
echo.

REM Check if API keys are configured
findstr /C:"sk-or-v1" "krishi-backend\ml_service\.env" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] OpenRouter API Key configured
) else (
    echo [WARNING] OpenRouter API Key not configured
)

findstr /C:"579b464db66ec23bdd" "krishi-backend\ml_service\.env" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Data.gov.in API Key configured
) else (
    echo [WARNING] Data.gov.in API Key not configured
)

findstr /C:"krishi-jwt-secret" "krishi-backend\backend-java\.env" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] JWT Secret configured
) else (
    echo [WARNING] JWT Secret not configured
)

echo.
echo ========================================
echo Next Steps
echo ========================================
echo.
echo 1. Review .env files and update if needed
echo 2. Run: START_COMPLETE_APP.bat
echo 3. Test: curl http://localhost:8081/api/health
echo 4. Test: curl http://localhost:8000/health
echo.
pause
