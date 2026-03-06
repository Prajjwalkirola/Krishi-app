# Calling System Setup Guide

## Prerequisites

1. **Java 17+** installed
2. **Maven** for building
3. **PostgreSQL** or H2 database
4. **Twilio Account** (or Exotel for India)
5. **Google Cloud Account** (for Speech APIs)

## Step 1: Twilio Setup

### Create Twilio Account
1. Go to https://www.twilio.com/
2. Sign up for a free trial account
3. Get your Account SID and Auth Token
4. Purchase a phone number with Voice capabilities

### Configure Webhooks
In Twilio Console, configure your phone number:
- **Voice URL:** `https://your-domain.com/api/ivr/incoming-call`
- **Method:** POST
- **Status Callback:** `https://your-domain.com/api/ivr/status-callback`

## Step 2: Google Cloud Setup

### Enable Speech APIs
1. Go to Google Cloud Console
2. Create a new project
3. Enable these APIs:
   - Cloud Speech-to-Text API
   - Cloud Text-to-Speech API
4. Create API credentials
5. Download the service account key JSON

## Step 3: Backend Configuration

### Update application.yml

```yaml
# Twilio Configuration
twilio:
  account-sid: YOUR_TWILIO_ACCOUNT_SID
  auth-token: YOUR_TWILIO_AUTH_TOKEN
  phone-number: YOUR_TWILIO_PHONE_NUMBER

# Google Speech Configuration
google:
  speech:
    api-key: YOUR_GOOGLE_SPEECH_API_KEY
  tts:
    api-key: YOUR_GOOGLE_TTS_API_KEY

# AI Service Configuration
ai:
  service:
    api-key: YOUR_AI_API_KEY
    model: gemini-pro

# Application Base URL
app:
  base-url: https://your-domain.com
```

## Step 4: Copy Files to Backend

### Copy Model Files
```bash
cp "calling system/models/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/model/"
```

### Copy Service Files
```bash
cp "calling system/services/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/service/call/"
```

### Copy Controller Files
```bash
cp "calling system/controllers/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/controller/"
```

### Copy DTO Files
```bash
cp "calling system/dto/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/dto/call/"
```

### Copy Repository Files
```bash
cp "calling system/services/*Repository.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/repository/"
```

### Copy Utility Files
```bash
cp "calling system/utils/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/util/"
```

### Copy Config Files
```bash
cp "calling system/config/*.java" "krishi-backend/backend-java/src/main/java/com/krishi/app/scheduler/"
```

## Step 5: Update Dependencies

Add to `pom.xml` if not already present:

```xml
<!-- Twilio SDK -->
<dependency>
    <groupId>com.twilio.sdk</groupId>
    <artifactId>twilio</artifactId>
    <version>9.10.0</version>
</dependency>

<!-- Google Cloud Speech -->
<dependency>
    <groupId>com.google.cloud</groupId>
    <artifactId>google-cloud-speech</artifactId>
    <version>4.0.0</version>
</dependency>

<!-- Google Cloud Text-to-Speech -->
<dependency>
    <groupId>com.google.cloud</groupId>
    <artifactId>google-cloud-texttospeech</artifactId>
    <version>2.0.0</version>
</dependency>
```

## Step 6: Database Migration

The following tables will be created automatically:
- `call_sessions` - Active call tracking
- `call_logs` - Call history
- `voice_queries` - Voice-based queries
- `call_alerts` - Outbound alert calls

## Step 7: Build and Run

```bash
cd krishi-backend/backend-java
mvn clean install
mvn spring-boot:run
```

## Step 8: Test the System

### Test Incoming Call
1. Call your Twilio number
2. Follow the IVR menu
3. Test each option

### Test Outbound Alert
```bash
curl -X POST http://localhost:8081/api/calls/alert \
  -H "Content-Type: application/json" \
  -d '{
    "farmerId": 1,
    "alertType": "WEATHER",
    "priority": "HIGH",
    "message": "Heavy rain expected tomorrow"
  }'
```

### Test Weather Alert
```bash
curl -X POST "http://localhost:8081/api/calls/weather-alert?location=Delhi&message=Heavy+rain+alert"
```

## Step 9: Deploy to Production

### Option 1: AWS Deployment
1. Deploy backend to AWS Elastic Beanstalk
2. Use AWS RDS for database
3. Configure SSL certificate
4. Update Twilio webhooks with production URL

### Option 2: Azure Deployment
1. Deploy to Azure App Service
2. Use Azure Database for PostgreSQL
3. Configure custom domain with SSL
4. Update Twilio webhooks

### Option 3: Google Cloud Deployment
1. Deploy to Google App Engine
2. Use Cloud SQL
3. Configure SSL
4. Update Twilio webhooks

## Step 10: Monitoring

### Enable Logging
Check logs for:
- Call success rate
- Failed calls
- Average call duration
- Most common queries

### Set Up Alerts
Configure alerts for:
- High call failure rate
- API errors
- Database connection issues

## Alternative: Exotel Setup (India)

For Indian deployments, you can use Exotel instead of Twilio:

1. Sign up at https://exotel.com/
2. Get API credentials
3. Update configuration:
```yaml
exotel:
  api-key: YOUR_EXOTEL_API_KEY
  api-token: YOUR_EXOTEL_API_TOKEN
  sid: YOUR_EXOTEL_SID
  phone-number: YOUR_EXOTEL_NUMBER
```

## Troubleshooting

### Issue: Calls not connecting
- Check Twilio webhook URLs
- Verify phone number format
- Check firewall settings

### Issue: Speech recognition not working
- Verify Google API credentials
- Check language settings
- Test with clear audio

### Issue: Database errors
- Check database connection
- Verify table creation
- Check entity mappings

## Cost Optimization

1. **Cache frequent queries** - Reduce AI API calls
2. **Use regional numbers** - Lower call costs
3. **Optimize TTS usage** - Cache common responses
4. **Implement call queuing** - Manage concurrent calls

## Security Best Practices

1. **Encrypt API keys** - Use environment variables
2. **Validate phone numbers** - Prevent spam
3. **Rate limiting** - Prevent abuse
4. **Audit logging** - Track all calls
5. **PII protection** - Encrypt sensitive data

## Support

For issues or questions:
- Email: support@krishi-ai.com
- Documentation: /calling system/docs/
- GitHub Issues: [Your repo URL]
