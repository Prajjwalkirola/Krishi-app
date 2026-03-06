@echo off
echo Setting up PostgreSQL for Krishi Backend...

docker run -d ^
  --name krishi-postgres ^
  -e POSTGRES_DB=krishi_db ^
  -e POSTGRES_USER=postgres ^
  -e POSTGRES_PASSWORD=postgres ^
  -p 5432:5432 ^
  postgres:15-alpine

timeout /t 5 /nobreak >nul

echo PostgreSQL is running on localhost:5432
echo Database: krishi_db
echo Username: postgres
echo Password: postgres
echo.
echo To stop: docker stop krishi-postgres
echo To start: docker start krishi-postgres
pause
