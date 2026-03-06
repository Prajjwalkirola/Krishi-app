# Krishi Backend Configuration Guide

## 1. Database Setup (PostgreSQL)

### Start PostgreSQL
```bash
SETUP_POSTGRES.bat
```

This creates a PostgreSQL container with:
- Database: krishi_db
- Username: postgres
- Password: postgres
- Port: 5432

### Verify Connection
```bash
docker exec -it krishi-postgres psql -U postgres -d krishi_db
```

## 2. API Keys Configuration

Create `.env` file in `backend-java/` directory:
```bash
copy .env.example .env
```

Edit `.env` and add your API keys:
- **Weather API**: Get from https://openweathermap.org/api
- **Gemini AI**: Get from https://makersuite.google.com/app/apikey
- **Google Speech/TTS**: Get from https://console.cloud.google.com/

## 3. ML Service Setup

### Install Dependencies
```bash
cd krishi-backend\ml_service
pip install -r requirements.txt
```

### Start ML Service
```bash
python app.py
```

Runs on: http://localhost:8000

## 4. Asterisk/SIP Configuration

### Zoiper Settings
- **Username**: krishi-user
- **Password**: krishi123
- **Domain**: localhost (or your machine IP)
- **Port**: 5060
- **Transport**: UDP

### Firewall Rules
Allow UDP port 5060:
```bash
netsh advfirewall firewall add rule name="Asterisk SIP" dir=in action=allow protocol=UDP localport=5060
```

### Test from Zoiper
Dial: `s` to access IVR menu

## 5. Flutter App Configuration

### For Android Emulator
Change backend URL from `localhost` to `10.0.2.2`:

```dart
// lib/config/api_config.dart
static const String baseUrl = 'http://10.0.2.2:8081';
static const String mlServiceUrl = 'http://10.0.2.2:8000';
```

### For Physical Device
Use your machine's IP address:
```dart
static const String baseUrl = 'http://192.168.1.100:8081';
```

## 6. Start All Services

Run the all-in-one script:
```bash
START_ALL_SERVICES.bat
```

This starts:
1. PostgreSQL (port 5432)
2. Asterisk PBX (port 5060)
3. ML Service (port 8000)
4. Java Backend (port 8081)

## 7. Verify Services

### Check PostgreSQL
```bash
docker ps | findstr krishi-postgres
```

### Check Asterisk
```bash
docker ps | findstr krishi-asterisk
```

### Check ML Service
```
curl http://localhost:8000/health
```

### Check Java Backend
```
curl http://localhost:8081/actuator/health
```

## 8. Common Issues

### Issue: Data disappears on restart
**Solution**: Switched to PostgreSQL. Data now persists.

### Issue: AI not responding
**Solution**: Add AI_API_KEY to .env file

### Issue: ML predictions fail
**Solution**: Ensure ML service is running and models are loaded

### Issue: Zoiper 408 timeout
**Solution**: 
- Check Asterisk is running: `docker ps`
- Verify firewall allows UDP 5060
- Use machine IP instead of localhost in Zoiper

### Issue: App can't reach backend
**Solution**: Use 10.0.2.2 for emulator, not localhost

### Issue: Login bypass
**Solution**: Check authentication middleware in backend

## 9. Environment Variables

Set in Windows:
```bash
setx AI_API_KEY "your_key_here"
setx WEATHER_API_KEY "your_key_here"
```

Or use `.env` file (recommended).

## 10. Production Checklist

- [ ] PostgreSQL configured with strong password
- [ ] All API keys added to .env
- [ ] ML models downloaded and loaded
- [ ] Asterisk SIP users configured
- [ ] Backend URL updated in Flutter app
- [ ] Firewall rules configured
- [ ] SSL/TLS certificates installed (for production)
- [ ] Database backups scheduled
