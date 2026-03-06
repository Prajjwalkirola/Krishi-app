@echo off
REM Quick Integration Script for Calling System
REM This script copies all calling system files to the backend

echo ========================================
echo Krishi Calling System Integration
echo ========================================
echo.

set SOURCE_DIR=calling system
set BACKEND_DIR=krishi-backend\backend-java\src\main\java\com\krishi\app

echo Step 1: Creating directories...
if not exist "%BACKEND_DIR%\service\call" mkdir "%BACKEND_DIR%\service\call"
if not exist "%BACKEND_DIR%\dto\call" mkdir "%BACKEND_DIR%\dto\call"

echo Step 2: Copying model files...
copy "%SOURCE_DIR%\models\*.java" "%BACKEND_DIR%\model\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy model files
    pause
    exit /b 1
)

echo Step 3: Copying repository files...
copy "%SOURCE_DIR%\services\*Repository.java" "%BACKEND_DIR%\repository\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy repository files
    pause
    exit /b 1
)

echo Step 4: Copying service files...
copy "%SOURCE_DIR%\services\CallService.java" "%BACKEND_DIR%\service\call\" /Y
copy "%SOURCE_DIR%\services\SpeechService.java" "%BACKEND_DIR%\service\call\" /Y
copy "%SOURCE_DIR%\services\AIAdvisorService.java" "%BACKEND_DIR%\service\call\" /Y
copy "%SOURCE_DIR%\services\OutboundCallService.java" "%BACKEND_DIR%\service\call\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy service files
    pause
    exit /b 1
)

echo Step 5: Copying controller files...
copy "%SOURCE_DIR%\controllers\*.java" "%BACKEND_DIR%\controller\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy controller files
    pause
    exit /b 1
)

echo Step 6: Copying DTO files...
copy "%SOURCE_DIR%\dto\*.java" "%BACKEND_DIR%\dto\call\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy DTO files
    pause
    exit /b 1
)

echo Step 7: Copying utility files...
copy "%SOURCE_DIR%\utils\*.java" "%BACKEND_DIR%\util\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy utility files
    pause
    exit /b 1
)

echo Step 8: Copying scheduler files...
copy "%SOURCE_DIR%\config\*.java" "%BACKEND_DIR%\scheduler\" /Y
if %errorlevel% neq 0 (
    echo ERROR: Failed to copy scheduler files
    pause
    exit /b 1
)

echo.
echo ========================================
echo Integration Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Update application.yml with Twilio and Google credentials
echo 2. Add language field to Farmer model if not present
echo 3. Add findByLocation and findByPhoneNumber to FarmerRepository
echo 4. Build the project: mvn clean install
echo 5. Run the application: mvn spring-boot:run
echo 6. Test with mock simulator: python "calling system\mock_ivr_simulator.py"
echo.
echo For detailed instructions, see:
echo - calling system\docs\INTEGRATION_GUIDE.md
echo - calling system\docs\SETUP_GUIDE.md
echo - calling system\docs\API_DOCUMENTATION.md
echo.

pause
