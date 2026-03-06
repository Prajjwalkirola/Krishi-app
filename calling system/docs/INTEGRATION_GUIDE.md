# Backend Integration Guide

## Overview
This guide explains how to integrate the calling system with your existing Krishi backend.

## File Structure

```
calling system/
├── models/              # Entity models
│   ├── CallSession.java
│   ├── CallLog.java
│   ├── VoiceQuery.java
│   └── CallAlert.java
├── services/            # Business logic & repositories
│   ├── CallService.java
│   ├── SpeechService.java
│   ├── AIAdvisorService.java
│   ├── OutboundCallService.java
│   ├── CallSessionRepository.java
│   ├── CallLogRepository.java
│   ├── VoiceQueryRepository.java
│   └── CallAlertRepository.java
├── controllers/         # REST endpoints
│   ├── EnhancedIVRController.java
│   └── CallController.java
├── dto/                 # Data transfer objects
│   ├── IncomingCallDTO.java
│   ├── SpeechInputDTO.java
│   ├── AlertCallRequestDTO.java
│   └── CallResponseDTO.java
├── config/              # Configuration
│   └── CallScheduler.java
├── utils/               # Utilities
│   └── TwiMLHelper.java
└── docs/                # Documentation
    ├── API_DOCUMENTATION.md
    └── SETUP_GUIDE.md
```

## Integration Steps

### Step 1: Copy Model Files

Copy all model files to your backend:

```bash
# Windows
copy "calling system\models\*.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\model\"

# Linux/Mac
cp calling\ system/models/*.java krishi-backend/backend-java/src/main/java/com/krishi/app/model/
```

Files to copy:
- CallSession.java
- CallLog.java
- VoiceQuery.java
- CallAlert.java

### Step 2: Copy Repository Files

Copy repository interfaces:

```bash
# Windows
copy "calling system\services\*Repository.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\repository\"

# Linux/Mac
cp calling\ system/services/*Repository.java krishi-backend/backend-java/src/main/java/com/krishi/app/repository/
```

Files to copy:
- CallSessionRepository.java
- CallLogRepository.java
- VoiceQueryRepository.java
- CallAlertRepository.java

### Step 3: Copy Service Files

Create the call service package and copy services:

```bash
# Windows
mkdir "krishi-backend\backend-java\src\main\java\com\krishi\app\service\call"
copy "calling system\services\CallService.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\service\call\"
copy "calling system\services\SpeechService.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\service\call\"
copy "calling system\services\AIAdvisorService.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\service\call\"
copy "calling system\services\OutboundCallService.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\service\call\"

# Linux/Mac
mkdir -p krishi-backend/backend-java/src/main/java/com/krishi/app/service/call
cp calling\ system/services/CallService.java krishi-backend/backend-java/src/main/java/com/krishi/app/service/call/
cp calling\ system/services/SpeechService.java krishi-backend/backend-java/src/main/java/com/krishi/app/service/call/
cp calling\ system/services/AIAdvisorService.java krishi-backend/backend-java/src/main/java/com/krishi/app/service/call/
cp calling\ system/services/OutboundCallService.java krishi-backend/backend-java/src/main/java/com/krishi/app/service/call/
```

### Step 4: Copy Controller Files

Copy the enhanced controllers:

```bash
# Windows
copy "calling system\controllers\EnhancedIVRController.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\controller\"
copy "calling system\controllers\CallController.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\controller\"

# Linux/Mac
cp calling\ system/controllers/EnhancedIVRController.java krishi-backend/backend-java/src/main/java/com/krishi/app/controller/
cp calling\ system/controllers/CallController.java krishi-backend/backend-java/src/main/java/com/krishi/app/controller/
```

### Step 5: Copy DTO Files

Create DTO package and copy files:

```bash
# Windows
mkdir "krishi-backend\backend-java\src\main\java\com\krishi\app\dto\call"
copy "calling system\dto\*.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\dto\call\"

# Linux/Mac
mkdir -p krishi-backend/backend-java/src/main/java/com/krishi/app/dto/call
cp calling\ system/dto/*.java krishi-backend/backend-java/src/main/java/com/krishi/app/dto/call/
```

### Step 6: Copy Utility Files

Copy utility classes:

```bash
# Windows
copy "calling system\utils\TwiMLHelper.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\util\"

# Linux/Mac
cp calling\ system/utils/TwiMLHelper.java krishi-backend/backend-java/src/main/java/com/krishi/app/util/
```

### Step 7: Copy Scheduler

Copy the call scheduler:

```bash
# Windows
copy "calling system\config\CallScheduler.java" "krishi-backend\backend-java\src\main\java\com\krishi\app\scheduler\"

# Linux/Mac
cp calling\ system/config/CallScheduler.java krishi-backend/backend-java/src/main/java/com/krishi/app/scheduler/
```

### Step 8: Update Configuration

Add to `application.yml`:

```yaml
# Google Speech Configuration
google:
  speech:
    api-key: ${GOOGLE_SPEECH_API_KEY:}
  tts:
    api-key: ${GOOGLE_TTS_API_KEY:}

# AI Service Configuration
ai:
  service:
    api-key: ${AI_API_KEY:}
    model: gemini-pro

# Application Base URL
app:
  base-url: ${APP_BASE_URL:http://localhost:8081}
```

### Step 9: Update Farmer Model

Add language field to Farmer model if not present:

```java
@Column
private String language; // hi, en

public String getLanguage() { return language; }
public void setLanguage(String language) { this.language = language; }
```

Add method to FarmerRepository:

```java
List<Farmer> findByLocation(String location);
Optional<Farmer> findByPhoneNumber(String phoneNumber);
```

### Step 10: Build and Test

```bash
cd krishi-backend/backend-java
mvn clean install
mvn spring-boot:run
```

## Verification Checklist

- [ ] All model files copied
- [ ] All repository files copied
- [ ] All service files copied
- [ ] All controller files copied
- [ ] All DTO files copied
- [ ] Utility files copied
- [ ] Scheduler copied
- [ ] Configuration updated
- [ ] Farmer model updated
- [ ] Application builds successfully
- [ ] Application starts without errors
- [ ] Database tables created
- [ ] API endpoints accessible

## Testing

### Test with Mock Simulator

```bash
cd "calling system"
python mock_ivr_simulator.py
```

### Test API Endpoints

```bash
# Test incoming call
curl -X POST http://localhost:8081/api/ivr/incoming-call \
  -d "CallSid=CA123456" \
  -d "From=+919876543210" \
  -d "To=+911234567890"

# Test alert scheduling
curl -X POST http://localhost:8081/api/calls/alert \
  -H "Content-Type: application/json" \
  -d '{
    "farmerId": 1,
    "alertType": "WEATHER",
    "priority": "HIGH",
    "message": "Heavy rain expected"
  }'

# Test analytics
curl http://localhost:8081/api/calls/analytics
```

## Database Schema

The following tables will be created:

### call_sessions
- id (BIGINT, PK)
- call_sid (VARCHAR, UNIQUE)
- phone_number (VARCHAR)
- farmer_id (BIGINT, FK)
- status (VARCHAR)
- current_menu (VARCHAR)
- language (VARCHAR)
- conversation_context (TEXT)
- start_time (TIMESTAMP)
- end_time (TIMESTAMP)
- duration (INTEGER)
- last_query (TEXT)
- last_response (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

### call_logs
- id (BIGINT, PK)
- call_sid (VARCHAR)
- phone_number (VARCHAR)
- farmer_id (BIGINT, FK)
- call_type (VARCHAR)
- call_purpose (VARCHAR)
- status (VARCHAR)
- duration (INTEGER)
- summary (TEXT)
- queries (TEXT)
- responses (TEXT)
- call_time (TIMESTAMP)
- created_at (TIMESTAMP)

### voice_queries
- id (BIGINT, PK)
- call_session_id (BIGINT, FK)
- farmer_id (BIGINT, FK)
- audio_url (TEXT)
- transcribed_text (TEXT)
- language (VARCHAR)
- ai_response (TEXT)
- query_type (VARCHAR)
- confidence (FLOAT)
- created_at (TIMESTAMP)

### call_alerts
- id (BIGINT, PK)
- farmer_id (BIGINT, FK)
- alert_type (VARCHAR)
- priority (VARCHAR)
- message (TEXT)
- status (VARCHAR)
- call_sid (VARCHAR)
- scheduled_time (TIMESTAMP)
- sent_time (TIMESTAMP)
- answered_time (TIMESTAMP)
- retry_count (INTEGER)
- max_retries (INTEGER)
- failure_reason (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

## Troubleshooting

### Issue: Compilation errors
**Solution:** Ensure all dependencies are in pom.xml and all imports are correct

### Issue: Database errors
**Solution:** Check that Farmer entity exists and has required fields

### Issue: Bean creation errors
**Solution:** Verify all @Autowired dependencies are available

### Issue: API endpoints not found
**Solution:** Check that controllers are in the correct package and have @RestController annotation

## Next Steps

1. Configure Twilio webhooks
2. Set up Google Cloud credentials
3. Test with real phone calls
4. Deploy to production
5. Monitor call logs and analytics

## Support

For issues or questions:
- Check docs/API_DOCUMENTATION.md
- Check docs/SETUP_GUIDE.md
- Review error logs in console
