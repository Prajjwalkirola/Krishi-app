# 📞 Krishi AI Farm Helpline - Complete Calling System

## 🎯 Project Summary

A fully functional IVR (Interactive Voice Response) + AI-powered calling system that enables farmers to access agricultural advice, weather updates, crop recommendations, and disease diagnosis through simple phone calls - no smartphone or internet required.

## ✨ Key Features

### ✅ Inbound Call Features
- **Multi-language IVR Menu** (Hindi, English)
- **Weather Information** - Voice-based weather queries
- **Crop Advice** - AI-powered crop recommendations
- **Disease Diagnosis** - Voice description of symptoms
- **AI Voice Advisor** - Natural conversation with AI
- **Call Session Management** - Track active calls
- **Call History** - Complete call logs

### ✅ Outbound Call Features
- **Automated Weather Alerts** - Call farmers before rain/frost
- **Pest Outbreak Alerts** - Notify about pest threats
- **Irrigation Reminders** - Scheduled reminders
- **Harvest Alerts** - Optimal harvest time notifications
- **Retry Logic** - Automatic retry for failed calls
- **Bulk Alerts** - Send alerts to multiple farmers

### ✅ AI & Speech Features
- **Speech-to-Text** - Convert farmer voice to text
- **Text-to-Speech** - Convert responses to voice
- **AI Processing** - Gemini/OpenAI integration
- **Context-Aware Responses** - Personalized advice
- **Multi-language Support** - Hindi, English, and more

### ✅ Analytics & Monitoring
- **Call Analytics** - Success rates, duration, patterns
- **Query Tracking** - Most common farmer questions
- **Regional Insights** - Location-based trends
- **Performance Metrics** - System health monitoring

## 📁 Project Structure

```
calling system/
├── README.md                          # Main documentation
├── integrate.bat                      # Quick integration script
├── mock_ivr_simulator.py             # Testing tool
│
├── models/                            # Entity models
│   ├── CallSession.java              # Active call tracking
│   ├── CallLog.java                  # Call history
│   ├── VoiceQuery.java               # Voice queries
│   └── CallAlert.java                # Outbound alerts
│
├── services/                          # Business logic
│   ├── CallService.java              # Call management
│   ├── SpeechService.java            # Speech processing
│   ├── AIAdvisorService.java         # AI integration
│   ├── OutboundCallService.java      # Alert calls
│   ├── CallSessionRepository.java    # DB access
│   ├── CallLogRepository.java        # DB access
│   ├── VoiceQueryRepository.java     # DB access
│   └── CallAlertRepository.java      # DB access
│
├── controllers/                       # REST endpoints
│   ├── EnhancedIVRController.java    # IVR webhooks
│   └── CallController.java           # Call management API
│
├── dto/                               # Data transfer objects
│   ├── IncomingCallDTO.java
│   ├── SpeechInputDTO.java
│   ├── AlertCallRequestDTO.java
│   └── CallResponseDTO.java
│
├── config/                            # Configuration
│   ├── CallScheduler.java            # Automated tasks
│   └── .env.example                  # Environment template
│
├── utils/                             # Utilities
│   └── TwiMLHelper.java              # TwiML generation
│
└── docs/                              # Documentation
    ├── API_DOCUMENTATION.md          # API reference
    ├── SETUP_GUIDE.md                # Setup instructions
    ├── INTEGRATION_GUIDE.md          # Integration steps
    └── ARCHITECTURE.md               # System architecture
```

## 🚀 Quick Start (3 Steps)

### Step 1: Run Integration Script
```bash
# Windows
integrate.bat

# This copies all files to your backend
```

### Step 2: Configure Credentials
Edit `krishi-backend/backend-java/src/main/resources/application.yml`:

```yaml
twilio:
  account-sid: YOUR_TWILIO_ACCOUNT_SID
  auth-token: YOUR_TWILIO_AUTH_TOKEN
  phone-number: YOUR_TWILIO_PHONE_NUMBER

google:
  speech:
    api-key: YOUR_GOOGLE_SPEECH_API_KEY
  tts:
    api-key: YOUR_GOOGLE_TTS_API_KEY

ai:
  service:
    api-key: YOUR_AI_API_KEY
    model: gemini-pro
```

### Step 3: Build & Run
```bash
cd krishi-backend/backend-java
mvn clean install
mvn spring-boot:run
```

## 🧪 Testing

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

# Schedule alert
curl -X POST http://localhost:8081/api/calls/alert \
  -H "Content-Type: application/json" \
  -d '{
    "farmerId": 1,
    "alertType": "WEATHER",
    "priority": "HIGH",
    "message": "Heavy rain expected tomorrow"
  }'

# Get analytics
curl http://localhost:8081/api/calls/analytics
```

## 📞 IVR Menu Flow

```
Incoming Call
    ↓
Welcome Message (Hindi + English)
    ↓
Language Selection
    Press 1 → Hindi
    Press 2 → English
    ↓
Main Menu
    Press 1 → Weather Information
    Press 2 → Crop Advice
    Press 3 → Disease Help
    Press 4 → AI Voice Advisor
    Press 9 → Repeat Menu
    ↓
Voice Input / Response
    ↓
End Call
```

## 🔌 API Endpoints

### IVR Webhooks (Twilio)
- `POST /api/ivr/incoming-call` - Call entry point
- `POST /api/ivr/language` - Language selection
- `POST /api/ivr/menu` - Menu navigation
- `POST /api/ivr/weather-response` - Weather query
- `POST /api/ivr/ai-response` - AI advisor
- `GET /api/ivr/alert-message` - Alert playback

### Call Management
- `GET /api/calls/history/{farmerId}` - Call history
- `GET /api/calls/recent` - Recent calls
- `POST /api/calls/alert` - Schedule alert
- `POST /api/calls/weather-alert` - Weather alert
- `POST /api/calls/pest-alert` - Pest alert
- `GET /api/calls/analytics` - Analytics

## 🗄️ Database Tables

### call_sessions
Tracks active calls with menu state and context

### call_logs
Historical record of all calls with duration and summary

### voice_queries
Voice-based queries with transcriptions and AI responses

### call_alerts
Outbound alert management with retry logic

## 🔧 Configuration

### Required Services
1. **Twilio** - Cloud telephony (or Exotel for India)
2. **Google Cloud** - Speech APIs
3. **AI Service** - Gemini or OpenAI
4. **Database** - PostgreSQL or H2

### Environment Variables
See `config/.env.example` for all configuration options

## 📚 Documentation

- **[API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)** - Complete API reference
- **[SETUP_GUIDE.md](docs/SETUP_GUIDE.md)** - Detailed setup instructions
- **[INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md)** - Step-by-step integration
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture

## 🎨 Key Components

### CallService
Manages call sessions, tracks state, creates logs

### SpeechService
Handles speech-to-text and text-to-speech conversion

### AIAdvisorService
Processes voice queries with AI, provides farming advice

### OutboundCallService
Manages automated alert calls with retry logic

### TwilioService
Integrates with Twilio for voice calls and SMS

## 🌟 Use Cases

### For Farmers
- ✅ Get weather updates by calling
- ✅ Ask crop-related questions
- ✅ Report disease symptoms
- ✅ Receive automated alerts
- ✅ No smartphone needed

### For System
- ✅ Automated weather alerts
- ✅ Pest outbreak notifications
- ✅ Irrigation reminders
- ✅ Harvest time alerts
- ✅ Emergency broadcasts

## 🔒 Security Features

- Phone number verification
- Twilio signature validation
- Rate limiting
- Call recording encryption
- PII data protection
- Audit logging

## 📊 Analytics Tracked

- Total calls (inbound/outbound)
- Call success rate
- Average call duration
- Most common queries
- Regional usage patterns
- Error rates
- Response times

## 🌍 Language Support

- **Hindi** (primary) - Polly.Aditi voice
- **English** - Alice voice
- **Extensible** - Add more languages easily

## 💰 Cost Optimization

- Cache frequent queries
- Optimize TTS usage
- Use regional numbers
- Implement call queuing
- Smart retry logic

## 🚨 Monitoring & Alerts

- Call success rate monitoring
- Failed call alerts
- API error tracking
- Performance metrics
- Database health checks

## 🔄 Automated Tasks

### Scheduled Jobs
- Process pending alerts (every 5 minutes)
- Retry failed alerts (every 30 minutes)
- Weather alert broadcasts (scheduled)
- Irrigation reminders (scheduled)

## 🛠️ Troubleshooting

### Common Issues

**Issue:** Calls not connecting
- Check Twilio webhook URLs
- Verify phone number format
- Check firewall settings

**Issue:** Speech recognition not working
- Verify Google API credentials
- Check language settings
- Test with clear audio

**Issue:** Database errors
- Check database connection
- Verify table creation
- Check entity mappings

## 📈 Scalability

- Stateless services for horizontal scaling
- Redis caching for performance
- Queue-based alert processing
- Load balancing support
- Database connection pooling

## 🎯 Future Enhancements

- [ ] Video calling support
- [ ] More regional languages
- [ ] Advanced sentiment analysis
- [ ] IoT sensor integration
- [ ] WhatsApp integration
- [ ] SMS fallback
- [ ] Voice biometrics

## 🤝 Integration with Existing Backend

The calling system seamlessly integrates with your existing:
- ✅ Farmer management
- ✅ Crop tracking
- ✅ Weather service
- ✅ Disease detection
- ✅ ML predictions
- ✅ Authentication

## 📞 Support

For issues or questions:
- Check documentation in `docs/` folder
- Review error logs
- Test with mock simulator
- Email: support@krishi-ai.com

## 🎉 Benefits

### For Farmers
- 📱 No smartphone required
- 🌐 No internet needed
- 🗣️ Voice-based interaction
- 🌍 Local language support
- ⚡ Instant advice
- 🔔 Automated alerts

### For System
- 📊 Rich analytics
- 🤖 AI-powered
- 📈 Scalable
- 🔒 Secure
- 💰 Cost-effective
- 🔧 Easy to maintain

## 🏆 Production Ready

- ✅ Complete error handling
- ✅ Retry logic
- ✅ Logging & monitoring
- ✅ Security best practices
- ✅ Database optimization
- ✅ API documentation
- ✅ Testing tools
- ✅ Deployment guides

## 📝 License

This calling system is part of the Krishi AI Farm Helpline project.

---

**Made with ❤️ for Indian Farmers**

*Empowering farmers through technology, one call at a time.*
