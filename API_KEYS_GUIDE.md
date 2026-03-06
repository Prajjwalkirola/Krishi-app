# API Keys Configuration Guide

## ✅ Currently Configured Keys

### 1. OpenRouter API (AI/LLM Services)
**Key**: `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`
**Used For**: 
- AI chat responses
- Crop recommendations
- Disease diagnosis assistance
- Natural language processing

**Models Available**:
- Google Gemini Pro
- GPT-4
- Claude
- Llama 2

**Configuration**:
```bash
# ML Service (.env)
OPENROUTER_API_KEY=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

# Backend (.env)
AI_API_KEY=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
```

### 2. Data.gov.in API (Market Prices)
**Key**: `579b464db66ec23bdd000001e1bbe46af5644da870b46358e7673b02`
**Used For**:
- Agmarknet commodity prices
- Market trends
- Price forecasting
- Agricultural statistics

**Endpoints**:
- Commodity prices: `/resource/9ef84268-d588-465a-a308-a864a43d0070`
- Market data: `/resource/35985678-0d79-46b4-9ed6-6f13308a1d24`

**Configuration**:
```bash
# ML Service (.env)
DATA_GOV_IN_API_KEY=579b464db66ec23bdd000001e1bbe46af5644da870b46358e7673b02
```

### 3. JWT Secret (Authentication)
**Key**: `krishi-jwt-secret-key-2024-production-secure-token-12345678`
**Used For**:
- User authentication
- Session management
- API security

**Configuration**:
```bash
# Backend (.env)
JWT_SECRET=krishi-jwt-secret-key-2024-production-secure-token-12345678
```

## 🔑 Optional Keys (Can Add Later)

### 4. OpenWeatherMap API
**Get From**: https://openweathermap.org/api
**Free Tier**: 1000 calls/day
**Used For**:
- Real-time weather data
- Weather forecasting
- Climate analysis

**Configuration**:
```bash
# Backend (.env)
WEATHER_API_KEY=your_openweathermap_key

# ML Service (.env)
OPENWEATHER_API_KEY=your_openweathermap_key
```

### 5. Google Cloud APIs
**Get From**: https://console.cloud.google.com/
**Used For**:
- Speech-to-Text (voice commands)
- Text-to-Speech (IVR responses)
- Translation services

**Configuration**:
```bash
# Backend (.env)
GOOGLE_SPEECH_API_KEY=your_google_speech_key
GOOGLE_TTS_API_KEY=your_google_tts_key
```

## 📊 API Usage Limits

### OpenRouter
- **Free Tier**: $5 credit
- **Rate Limit**: 60 requests/minute
- **Models**: All models available
- **Cost**: Pay-as-you-go after free credit

### Data.gov.in
- **Free**: Unlimited
- **Rate Limit**: 1000 requests/hour
- **Authentication**: API key required
- **Data**: Government agricultural data

### OpenWeatherMap (Optional)
- **Free Tier**: 1000 calls/day
- **Rate Limit**: 60 calls/minute
- **Upgrade**: $40/month for 100K calls

## 🔒 Security Best Practices

### Current Setup
✅ API keys in .env files (not in code)
✅ .env files in .gitignore
✅ JWT secret configured
✅ CORS properly configured

### For Production
- [ ] Use environment variables (not .env files)
- [ ] Rotate API keys regularly
- [ ] Use secrets management (AWS Secrets Manager, Azure Key Vault)
- [ ] Enable API key restrictions (IP whitelist)
- [ ] Monitor API usage
- [ ] Set up alerts for unusual activity

## 🧪 Testing API Keys

### Test OpenRouter
```bash
curl -X POST https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer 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" \
  -H "Content-Type: application/json" \
  -d '{"model":"google/gemini-pro","messages":[{"role":"user","content":"Hello"}]}'
```

### Test Data.gov.in
```bash
curl "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key=579b464db66ec23bdd000001e1bbe46af5644da870b46358e7673b02&format=json&limit=5"
```

### Test Backend Health
```bash
curl http://localhost:8081/api/health
```

### Test ML Service Health
```bash
curl http://localhost:8000/health
```

## 📝 Environment Files Structure

### Backend (.env)
```
krishi-backend/backend-java/.env
├── Database credentials
├── API keys (OpenRouter, Weather, Google)
├── Service URLs (ML Service)
├── Asterisk configuration
└── JWT secret
```

### ML Service (.env)
```
krishi-backend/ml_service/.env
├── API keys (Data.gov.in, OpenRouter, Weather)
├── Service URLs (Backend)
├── Database URL
└── Model paths
```

## 🚀 Quick Setup

### 1. Configure Environment
```bash
CONFIGURE_ENV.bat
```

### 2. Validate Configuration
```bash
VALIDATE_PIPELINE.bat
```

### 3. Start Services
```bash
START_COMPLETE_APP.bat
```

## 🔍 Troubleshooting

### API Key Not Working
1. Check key is correctly copied (no extra spaces)
2. Verify key hasn't expired
3. Check API usage limits
4. Test key with curl command above

### Service Can't Read .env
1. Ensure .env file exists in correct directory
2. Check file encoding (UTF-8)
3. Restart service after changing .env
4. Check for syntax errors in .env

### Rate Limit Exceeded
1. Check API usage dashboard
2. Implement caching
3. Add retry logic with backoff
4. Upgrade to paid tier if needed

## 📈 Monitoring

### Check API Usage
- OpenRouter: https://openrouter.ai/dashboard
- Data.gov.in: Check response headers for rate limit info
- OpenWeatherMap: https://home.openweathermap.org/api_keys

### Logs
```bash
# Backend logs
cd krishi-backend/backend-java
mvnw.cmd spring-boot:run

# ML Service logs
cd krishi-backend/ml_service
python app.py
```

## ✅ Configuration Checklist

- [x] OpenRouter API key configured
- [x] Data.gov.in API key configured
- [x] JWT secret configured
- [x] Database credentials configured
- [x] Service URLs configured
- [ ] OpenWeatherMap API key (optional)
- [ ] Google Cloud APIs (optional)
- [x] .env files in .gitignore
- [x] API keys tested
- [x] Services can read .env files

## 🎯 All Set!

Your API keys are properly configured. The pipeline is ready to use.

Run `VALIDATE_PIPELINE.bat` to verify everything is working correctly.
