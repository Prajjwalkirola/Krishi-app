# Krishi Complete Pipeline Configuration & Testing Guide

## Prerequisites Check

### 1. Start Docker Desktop
```
Open Docker Desktop application
Wait for "Docker Desktop is running" status
```

### 2. Verify Docker
```bash
docker --version
docker ps
```

## Pipeline Components

### Component Status
| Service | Port | Status | Command |
|---------|------|--------|---------|
| PostgreSQL | 5432 | Required | `docker start krishi-postgres` |
| ML Service | 8000 | Required | `docker start krishi-ml-service` |
| Backend | 8081 | Required | Direct run with Maven |
| Asterisk | 5060 | Optional | `docker start krishi-asterisk` |

## Step-by-Step Startup

### Step 1: Start Docker Services
```bash
# Start PostgreSQL
docker start krishi-postgres

# Start ML Service (with Neural Engine)
docker start krishi-ml-service

# Start Asterisk (optional)
docker start krishi-asterisk
```

### Step 2: Start Backend
```bash
cd krishi-backend\backend-java
mvnw.cmd spring-boot:run -DskipTests
```

Wait 40 seconds for backend to fully start.

### Step 3: Verify Services

#### Test PostgreSQL
```bash
docker exec krishi-postgres psql -U postgres -d krishi_db -c "SELECT 1;"
```
Expected: `1` (1 row)

#### Test ML Service
```bash
curl http://localhost:8000/health
```
Expected: `{"status":"healthy","service":"ML Service",...}`

#### Test Backend
```bash
curl http://localhost:8081/api/health
```
Expected: `{"status":"UP"}`

#### Test Neural Engine
```bash
curl -X POST http://localhost:8000/smart-query/process \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"What is the weather?\"}"
```
Expected: `{"intent":"weather","confidence":0.85,...}`

## Automated Scripts

### Quick Start
```bash
FIX_PIPELINE.bat
```
Automatically starts all services and fixes common issues.

### Check Status
```bash
CHECK_PIPELINE.bat
```
Comprehensive health check of all components.

### Test Endpoints
```bash
TEST_ENDPOINTS.bat
```
Tests all API endpoints.

## Configuration Files

### Backend (.env)
Location: `krishi-backend/backend-java/.env`

```env
# Database
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/krishi_db
SPRING_DATASOURCE_USERNAME=postgres
SPRING_DATASOURCE_PASSWORD=postgres

# API Keys
AI_API_KEY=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
WEATHER_API_KEY=test-key-12345

# Services
ML_SERVICE_URL=http://localhost:8000

# JWT
JWT_SECRET=krishi-jwt-secret-key-2024-production-secure-token-12345678
```

### ML Service (.env)
Location: `krishi-backend/ml_service/.env`

```env
# API Keys
DATA_GOV_IN_API_KEY=579b464db66ec23bdd000001e1bbe46af5644da870b46358e7673b02
OPENROUTER_API_KEY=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

# Services
BACKEND_URL=http://localhost:8081
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/krishi_db
```

## Testing Pipeline

### 1. Database Connection
```bash
curl http://localhost:8081/api/crops
```
Should return list of crops (or empty array).

### 2. ML Service Integration
```bash
curl -X POST http://localhost:8000/disease/detect \
  -H "Content-Type: application/json" \
  -d "{\"image_data\":\"test\",\"location\":{}}"
```
Should return disease detection response.

### 3. Neural Engine
```bash
curl -X POST http://localhost:8000/smart-query/process \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"Check weather for wheat crop\"}"
```
Should return intent classification.

### 4. Backend to ML
```bash
curl http://localhost:8081/api/weather/predict
```
Should call ML service and return weather data.

## Flutter App Configuration

### API Client Configuration
File: `android applications/lib/core/network/api_client.dart`

```dart
// For Android Emulator
static String get baseUrl => "http://10.0.2.2:8081/api";
static String get mlServiceUrl => "http://10.0.2.2:8000";

// For Physical Device (replace with your IP)
// static String get baseUrl => "http://192.168.1.100:8081/api";
// static String get mlServiceUrl => "http://192.168.1.100:8000";
```

### Run Flutter App
```bash
cd "android applications"
flutter pub get
flutter run
```

## Troubleshooting

### Issue: Docker not running
**Solution**: Start Docker Desktop application

### Issue: Port already in use
**Solution**: 
```bash
# Find process using port
netstat -ano | findstr :8081

# Kill process
taskkill /PID <process_id> /F
```

### Issue: Backend won't start
**Solution**:
```bash
cd krishi-backend\backend-java
mvnw.cmd clean package -DskipTests
mvnw.cmd spring-boot:run -DskipTests
```

### Issue: ML Service not loading Neural Engine
**Solution**:
```bash
docker restart krishi-ml-service
docker logs krishi-ml-service
```
Look for: "Neural Engine loaded with X models"

### Issue: Database connection failed
**Solution**:
```bash
docker restart krishi-postgres
# Wait 5 seconds
docker exec krishi-postgres psql -U postgres -d krishi_db -c "SELECT 1;"
```

### Issue: Flutter can't connect
**Solution**:
1. Check backend is running: `curl http://localhost:8081/api/health`
2. Use `10.0.2.2` for emulator, not `localhost`
3. Use machine IP for physical device

## Pipeline Flow

```
Flutter App (Android)
    ↓
    ├─→ Backend (8081)
    │     ↓
    │     ├─→ PostgreSQL (5432)
    │     └─→ ML Service (8000)
    │           ↓
    │           └─→ Neural Engine
    │                 ├─→ Disease Detection
    │                 ├─→ Yield Prediction
    │                 ├─→ Soil Analysis
    │                 └─→ Smart Query
    │
    └─→ Asterisk (5060) [Optional]
```

## Success Criteria

✅ All services running
✅ All endpoints responding
✅ Neural Engine loaded
✅ Database connected
✅ Flutter app can fetch data
✅ Disease detection working
✅ Smart query processing working

## Quick Commands

```bash
# Start everything
FIX_PIPELINE.bat

# Check status
CHECK_PIPELINE.bat

# Test endpoints
TEST_ENDPOINTS.bat

# View logs
docker logs krishi-postgres
docker logs krishi-ml-service
docker logs krishi-asterisk

# Restart service
docker restart krishi-ml-service

# Stop all
docker stop krishi-postgres krishi-ml-service krishi-asterisk
```

## Next Steps

1. ✅ Start Docker Desktop
2. ✅ Run `FIX_PIPELINE.bat`
3. ✅ Wait 40 seconds
4. ✅ Run `CHECK_PIPELINE.bat`
5. ✅ Run Flutter app
6. ✅ Test features

## Support

If issues persist:
1. Check logs: `docker logs <container_name>`
2. Verify ports: `netstat -ano | findstr :8081`
3. Check configuration files exist
4. Ensure API keys are set
5. Restart Docker Desktop

---

**Pipeline Status**: Ready for testing after Docker Desktop starts
**Last Updated**: 2024
**Version**: 1.0.0
