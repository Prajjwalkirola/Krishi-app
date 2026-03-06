@echo off
echo ========================================
echo Krishi Pipeline Auto-Fix
echo ========================================
echo.

echo [1/6] Starting PostgreSQL...
docker start krishi-postgres 2>nul || docker run -d --name krishi-postgres -e POSTGRES_DB=krishi_db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15-alpine
timeout /t 3 /nobreak >nul
echo [OK] PostgreSQL started

echo.
echo [2/6] Starting ML Service...
docker start krishi-ml-service 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Rebuilding ML Service...
    cd krishi-backend\ml_service
    docker build -t docker-ml-service .
    docker run -d --name krishi-ml-service -p 8000:8000 --env-file .env docker-ml-service
    cd ..\..
)
timeout /t 5 /nobreak >nul
echo [OK] ML Service started

echo.
echo [3/6] Starting Asterisk...
docker start krishi-asterisk 2>nul || docker-compose -f docker-compose-asterisk.yml up -d
timeout /t 3 /nobreak >nul
echo [OK] Asterisk started

echo.
echo [4/6] Checking Backend...
tasklist | findstr java >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Starting Backend...
    start "Krishi Backend" cmd /k "cd /d d:\project\krishi-backend\backend-java && mvnw.cmd spring-boot:run -DskipTests"
    echo [OK] Backend starting (wait 40 seconds)
) else (
    echo [OK] Backend already running
)

echo.
echo [5/6] Verifying Configuration...
if not exist "krishi-backend\backend-java\.env" (
    echo [FIX] Creating backend .env from template
    copy "krishi-backend\backend-java\.env.example" "krishi-backend\backend-java\.env" >nul 2>&1
)

if not exist "krishi-backend\ml_service\.env" (
    echo [FIX] Creating ML service .env from template
    copy "krishi-backend\ml_service\.env.example" "krishi-backend\ml_service\.env" >nul 2>&1
)

echo.
echo [6/6] Installing Flutter Dependencies...
cd "android applications"
if not exist "pubspec.lock" (
    echo [FIX] Running flutter pub get...
    call flutter pub get
)
cd ..

echo.
echo ========================================
echo Auto-Fix Complete!
echo ========================================
echo.
echo Wait 40 seconds for backend to fully start, then run:
echo   CHECK_PIPELINE.bat
echo.
pause
