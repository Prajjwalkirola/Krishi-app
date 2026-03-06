# Calling System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FARMER (Phone Call)                          │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    TELEPHONY PROVIDER (Twilio/Exotel)                │
│  • Receives incoming calls                                           │
│  • Makes outbound calls                                              │
│  • Handles DTMF input                                                │
│  • Speech recognition                                                │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    KRISHI BACKEND (Spring Boot)                      │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              IVR CONTROLLER                                  │   │
│  │  • /api/ivr/incoming-call                                    │   │
│  │  • /api/ivr/menu                                             │   │
│  │  • /api/ivr/weather-response                                 │   │
│  │  • /api/ivr/ai-response                                      │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              CALL SERVICE LAYER                              │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │   │
│  │  │ CallService  │  │SpeechService │  │AIAdvisorSvc  │      │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │   │
│  │  ┌──────────────┐  ┌──────────────┐                        │   │
│  │  │OutboundCall  │  │TwilioService │                        │   │
│  │  │   Service    │  │              │                        │   │
│  │  └──────────────┘  └──────────────┘                        │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              DATA LAYER                                      │   │
│  │  • CallSession (active calls)                                │   │
│  │  • CallLog (history)                                         │   │
│  │  • VoiceQuery (voice queries)                                │   │
│  │  • CallAlert (outbound alerts)                               │   │
│  └─────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
        ┌───────────────────┐    ┌───────────────────┐
        │   DATABASE        │    │  EXTERNAL APIs    │
        │   (PostgreSQL)    │    │  • Weather API    │
        │                   │    │  • ML Service     │
        │  • call_sessions  │    │  • AI Service     │
        │  • call_logs      │    │  • Google Speech  │
        │  • voice_queries  │    │  • Google TTS     │
        │  • call_alerts    │    └───────────────────┘
        └───────────────────┘
```

## Call Flow Diagrams

### Inbound Call Flow

```
Farmer Calls
    │
    ▼
Twilio Receives Call
    │
    ▼
POST /api/ivr/incoming-call
    │
    ├─> Create CallSession
    │   └─> Save to Database
    │
    ▼
Return Welcome TwiML
    │
    ▼
Farmer Selects Language (1=Hindi, 2=English)
    │
    ▼
POST /api/ivr/language
    │
    ├─> Update CallSession
    │
    ▼
Return Main Menu TwiML
    │
    ▼
Farmer Selects Option (1-4)
    │
    ▼
POST /api/ivr/menu
    │
    ├─> Option 1: Weather
    │   └─> Speech Input → Weather API → TTS Response
    │
    ├─> Option 2: Crop Advice
    │   └─> Speech Input → ML Service → TTS Response
    │
    ├─> Option 3: Disease Help
    │   └─> Speech Input → AI Analysis → TTS Response
    │
    └─> Option 4: AI Advisor
        └─> Speech Input → AI Service → TTS Response
    │
    ▼
End Call
    │
    ├─> Update CallSession (status=COMPLETED)
    ├─> Calculate Duration
    └─> Create CallLog
```

### Outbound Alert Flow

```
System Detects Alert Condition
(Weather Alert / Pest Outbreak / etc.)
    │
    ▼
POST /api/calls/alert
    │
    ├─> Create CallAlert
    │   └─> Save to Database (status=PENDING)
    │
    ▼
Scheduler Picks Up Pending Alert
    │
    ▼
OutboundCallService.makeAlertCall()
    │
    ├─> Generate TwiML URL
    │   └─> /api/ivr/alert-message?alertId=123
    │
    ▼
Twilio Makes Call to Farmer
    │
    ├─> Update CallAlert (status=SENT)
    │
    ▼
Farmer Answers
    │
    ├─> Update CallAlert (status=ANSWERED)
    │
    ▼
Play Alert Message (TwiML)
    │
    ▼
End Call
    │
    └─> Create CallLog
```

### AI Voice Advisor Flow

```
Farmer Speaks Query
    │
    ▼
Twilio Speech Recognition
    │
    ├─> Converts Audio to Text
    │   └─> SpeechResult: "Which crop is best?"
    │
    ▼
POST /api/ivr/ai-response
    │
    ├─> Get CallSession
    ├─> Get Farmer Context
    │   └─> Location, Crops, Soil Type
    │
    ▼
AIAdvisorService.processVoiceQuery()
    │
    ├─> Build Context Prompt
    ├─> Call AI Service (Gemini/OpenAI)
    ├─> Get AI Response
    │
    ▼
Save VoiceQuery to Database
    │
    ▼
Convert Response to Speech (TTS)
    │
    ▼
Return TwiML with Voice Response
    │
    ▼
Farmer Hears Response
```

## Component Details

### 1. IVR Controller
**Responsibility:** Handle Twilio webhooks and generate TwiML responses

**Key Methods:**
- `handleIncomingCall()` - Entry point for calls
- `handleLanguage()` - Language selection
- `handleMenu()` - Main menu navigation
- `handleAIResponse()` - AI advisor interaction

### 2. Call Service
**Responsibility:** Manage call sessions and logging

**Key Methods:**
- `createCallSession()` - Start new call session
- `updateCallSession()` - Update session state
- `endCallSession()` - Complete call and create log
- `getCallHistory()` - Retrieve call history

### 3. Speech Service
**Responsibility:** Speech-to-Text and Text-to-Speech

**Key Methods:**
- `speechToText()` - Convert audio to text
- `textToSpeech()` - Convert text to audio
- `generateSpeechGatherTwiML()` - Create speech input TwiML

### 4. AI Advisor Service
**Responsibility:** Process voice queries with AI

**Key Methods:**
- `processVoiceQuery()` - Main query processing
- `diagnoseDiseaseFromVoice()` - Disease diagnosis
- `recommendCrop()` - Crop recommendations

### 5. Outbound Call Service
**Responsibility:** Manage automated alert calls

**Key Methods:**
- `scheduleAlertCall()` - Schedule future alert
- `sendAlertCall()` - Send immediate alert
- `sendWeatherAlert()` - Bulk weather alerts
- `retryFailedAlerts()` - Retry failed calls

## Database Schema

### call_sessions
Tracks active call sessions
- Stores current menu state
- Maintains conversation context
- Links to farmer profile

### call_logs
Historical record of all calls
- Inbound and outbound calls
- Call duration and status
- Summary of conversation

### voice_queries
Voice-based queries and responses
- Transcribed text
- AI responses
- Confidence scores

### call_alerts
Outbound alert management
- Scheduled alerts
- Retry logic
- Status tracking

## Integration Points

### External Services

1. **Twilio/Exotel**
   - Voice calls
   - SMS fallback
   - Speech recognition

2. **Google Cloud**
   - Speech-to-Text API
   - Text-to-Speech API
   - Translation API

3. **AI Services**
   - Gemini API
   - OpenAI API
   - Custom ML models

4. **Internal Services**
   - Weather Service
   - Crop Service
   - Disease Service
   - ML Service

## Security Considerations

1. **Phone Number Verification**
   - Validate caller identity
   - Link to farmer profile

2. **API Security**
   - Validate Twilio signatures
   - Rate limiting
   - JWT authentication for REST APIs

3. **Data Privacy**
   - Encrypt call recordings
   - PII protection
   - GDPR compliance

4. **Access Control**
   - Role-based access
   - Audit logging

## Scalability

### Horizontal Scaling
- Stateless services
- Load balancing
- Database connection pooling

### Caching
- Cache frequent queries
- Cache TTS responses
- Redis for session data

### Async Processing
- Queue-based alert processing
- Background job scheduling
- Webhook retry mechanism

## Monitoring & Analytics

### Metrics to Track
- Call success rate
- Average call duration
- Most common queries
- Regional usage patterns
- Error rates
- Response times

### Logging
- Call logs
- Error logs
- Performance logs
- Audit logs

## Disaster Recovery

### Backup Strategy
- Database backups
- Call recording backups
- Configuration backups

### Failover
- Multiple Twilio numbers
- Fallback to SMS
- Redundant servers

## Cost Optimization

1. **Reduce API Calls**
   - Cache responses
   - Batch processing
   - Smart retry logic

2. **Optimize Call Duration**
   - Concise messages
   - Skip unnecessary prompts
   - Efficient menu structure

3. **Use Regional Numbers**
   - Lower call costs
   - Better connectivity

## Future Enhancements

1. **Multi-language Support**
   - Regional languages
   - Automatic language detection

2. **Advanced AI Features**
   - Sentiment analysis
   - Intent recognition
   - Personalized responses

3. **Integration with IoT**
   - Sensor data in responses
   - Real-time field updates

4. **Video Calling**
   - Visual crop diagnosis
   - Expert consultations
