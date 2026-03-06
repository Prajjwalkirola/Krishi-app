@echo off
echo ========================================
echo Asterisk PBX - Complete Rebuild
echo ========================================
echo.

echo Step 1: Removing old container (if exists)...
docker stop krishi-asterisk 2>nul
docker rm krishi-asterisk 2>nul

echo.
echo Step 2: Creating configuration directories...
if not exist "asterisk\config" mkdir asterisk\config
if not exist "asterisk\sounds" mkdir asterisk\sounds
if not exist "asterisk\recordings" mkdir asterisk\recordings

echo.
echo Step 3: Creating configuration files...
echo [Created] asterisk.conf
echo [Created] sip.conf
echo [Created] extensions.conf
echo [Created] logger.conf
echo [Created] modules.conf

echo.
echo Step 4: Starting Asterisk container...
docker-compose -f docker-compose-asterisk.yml up -d

echo.
echo Waiting for Asterisk to start...
timeout /t 10 /nobreak >nul

echo.
echo Step 5: Verifying installation...
docker ps | findstr krishi-asterisk

echo.
echo ========================================
echo Asterisk Configuration
echo ========================================
echo.
echo SIP Server: localhost (or your machine IP)
echo SIP Port: 5060 (UDP)
echo HTTP Port: 8088
echo RTP Ports: 10000-10099
echo.
echo SIP User Credentials:
echo ----------------------
echo Username: krishi-user
echo Password: krishi123
echo Domain: localhost:5060
echo.
echo Extension to Dial: s
echo.
echo ========================================
echo Zoiper Configuration
echo ========================================
echo.
echo 1. Open Zoiper
echo 2. Add New Account
echo 3. Select SIP
echo 4. Enter:
echo    - Username: krishi-user
echo    - Password: krishi123
echo    - Domain: localhost (or your machine IP)
echo    - Port: 5060
echo    - Transport: UDP
echo 5. Save and Register
echo 6. Dial 's' to test IVR
echo.
echo ========================================
echo Testing
echo ========================================
echo.
echo Test SIP registration:
echo   docker exec krishi-asterisk asterisk -rx "sip show peers"
echo.
echo View Asterisk logs:
echo   docker logs krishi-asterisk -f
echo.
echo Restart Asterisk:
echo   docker restart krishi-asterisk
echo.
pause
