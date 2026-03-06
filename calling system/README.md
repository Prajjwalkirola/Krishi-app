# 📞 Krishi AI Farm Helpline - Calling System

## Overview
Complete IVR (Interactive Voice Response) + AI-powered calling system for farmers to access agricultural advice via phone calls.

## Features
✅ Incoming call handling with IVR menu
✅ Speech-to-Text for voice queries
✅ Text-to-Speech for responses
✅ AI-powered crop advice
✅ Weather alerts via voice
✅ Disease diagnosis through voice
✅ Outbound alert calls
✅ Multi-language support (Hindi, English)
✅ Call logging and analytics

## Architecture
```
Farmer Call → Twilio/Exotel → Backend API → ML Service → AI Processing → Voice Response
```

## System Components

### 1. Backend Integration (Java Spring Boot)
- **IVRController**: Handles incoming calls and menu navigation
- **CallService**: Core calling logic and session management
- **SpeechService**: Speech-to-Text and Text-to-Speech integration
- **AIAdvisorService**: AI-powered farming advice
- **OutboundCallService**: Automated alert calls

### 2. Models
- **CallSession**: Tracks active call sessions
- **CallLog**: Stores call history
- **VoiceQuery**: Stores voice-based queries
- **CallAlert**: Manages outbound alert calls

### 3. External Services
- **Twilio**: Cloud telephony (SMS + Voice)
- **Google Speech API**: Speech recognition
- **Google TTS**: Text-to-Speech
- **OpenAI/Gemini**: AI advisor

## Setup Instructions

### Prerequisites
- Java 17+
- Spring Boot 3.4+
- Twilio Account (or Exotel for India)
- Google Cloud Account (for Speech APIs)
- PostgreSQL/H2 Database

### Configuration
Add to `application.yml`:
```yaml
twilio:
  account-sid: YOUR_ACCOUNT_SID
  auth-token: YOUR_AUTH_TOKEN
  phone-number: YOUR_TWILIO_NUMBER

google:
  speech:
    api-key: YOUR_GOOGLE_API_KEY
  tts:
    api-key: YOUR_GOOGLE_TTS_KEY

ai:
  service:
    api-key: YOUR_AI_API_KEY
    model: gemini-pro
```

### API Endpoints

#### Incoming Call Webhooks
- `POST /api/ivr/incoming-call` - Initial call handler
- `POST /api/ivr/menu` - IVR menu handler
- `POST /api/ivr/weather` - Weather information
- `POST /api/ivr/crop-advice` - Crop advice
- `POST /api/ivr/disease-report` - Disease reporting
- `POST /api/ivr/ai-advisor` - AI voice advisor
- `POST /api/ivr/speech-input` - Handle speech input

#### Outbound Calls
- `POST /api/calls/alert` - Send alert call
- `POST /api/calls/weather-alert` - Weather alert call
- `POST /api/calls/pest-alert` - Pest outbreak alert

#### Call Management
- `GET /api/calls/history/{farmerId}` - Get call history
- `GET /api/calls/analytics` - Call analytics
- `GET /api/calls/session/{sessionId}` - Get call session details

## IVR Menu Flow

```
Incoming Call
    ↓
Greeting: "Namaste! Krishi AI Sewa mein aapka swagat hai"
    ↓
Main Menu:
    Press 1 → Weather Information
    Press 2 → Crop Advice
    Press 3 → Disease Help
    Press 4 → AI Voice Advisor
    Press 9 → Repeat Menu
    Press 0 → End Call
```

## Voice Processing Pipeline

```
Farmer Voice → Speech-to-Text → NLP Processing → AI Model → Response Text → Text-to-Speech → Voice Output
```

## Supported Languages
- Hindi (primary)
- English
- Regional languages (configurable)

## Testing
Use the mock IVR simulator for local testing without Twilio:
```bash
cd calling system
python mock_ivr_simulator.py
```

## Deployment
1. Deploy backend to cloud (AWS/Azure/GCP)
2. Configure Twilio webhook URLs
3. Set up SSL certificates
4. Configure environment variables
5. Test with real phone calls

## Security
- Phone number verification
- OTP for sensitive operations
- Call recording encryption
- PII data protection

## Monitoring
- Call success rate
- Average call duration
- Most common queries
- Regional usage patterns
- Error tracking

## Cost Optimization
- Cache frequent queries
- Optimize TTS usage
- Use regional numbers
- Implement call queuing

## Support
For issues or questions, contact: support@krishi-ai.com
