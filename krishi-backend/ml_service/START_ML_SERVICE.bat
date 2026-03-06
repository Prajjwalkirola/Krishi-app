@echo off
echo ============================================================
echo KRISHI ML SERVICE - PIPELINE STARTUP
echo ============================================================

cd /d d:\project\krishi-backend\ml_service

echo.
echo [1/5] Validating pipeline structure...
python validate_pipeline.py
if errorlevel 1 (
    echo ERROR: Pipeline validation failed
    pause
    exit /b 1
)

echo.
echo [2/5] Checking environment configuration...
if not exist .env (
    echo ERROR: .env file not found
    echo Please create .env file with required API keys
    pause
    exit /b 1
)

echo.
echo [3/5] Installing/Updating dependencies...
pip install -q -r requirements.txt

echo.
echo [4/5] Testing imports...
python -c "from pipelines.orchestrator import orchestrator; from core.neural_engine import neural_engine; print('✓ All imports successful')"
if errorlevel 1 (
    echo ERROR: Import test failed
    pause
    exit /b 1
)

echo.
echo [5/5] Starting ML Service...
echo Service will be available at: http://localhost:8000
echo Health check: http://localhost:8000/health
echo.
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

pause
