@echo off
echo Testing Krishi Pipeline Endpoints...
echo.

echo [1] Backend Health:
curl -s http://localhost:8081/api/health
echo.

echo [2] ML Service Health:
curl -s http://localhost:8000/health
echo.

echo [3] Crops Endpoint:
curl -s http://localhost:8081/api/crops
echo.

echo [4] Smart Query Test:
curl -s -X POST http://localhost:8000/smart-query/process -H "Content-Type: application/json" -d "{\"query\":\"What is the weather?\"}"
echo.

echo [5] Database Test:
docker exec krishi-postgres psql -U postgres -d krishi_db -c "SELECT COUNT(*) FROM crops;" 2>nul
echo.

pause
