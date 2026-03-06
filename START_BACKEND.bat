@echo off
echo Starting Krishi Backend...
cd krishi-backend\backend-java
start cmd /k "mvnw.cmd spring-boot:run"
echo Backend starting in new window...
echo.
echo Backend will run on: http://localhost:8081
echo.
echo Test calling system:
echo   cd "calling system"
echo   python mock_ivr_simulator.py
pause
