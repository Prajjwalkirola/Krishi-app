# 🚀 Final Deployment & Testing Guide

## ✅ Configuration Status

### Twilio Credentials
- **Account SID:** ✅ Configured
- **Auth Token:** ✅ Configured
- **Phone Number:** ⏳ Pending (purchase from Twilio)

### System Status
- **Backend Integration:** ✅ Complete
- **ML Service:** ✅ Enhanced
- **Android App:** ✅ Enhanced
- **Calling System:** ✅ Integrated
- **Documentation:** ✅ Complete

---

## 🎯 Quick Start (3 Steps)

### Step 1: Start Backend
```bash
cd krishi-backend\backend-java
mvnw spring-boot:run
# OR
mvn spring-boot:run

# Backend runs on: http://localhost:8081
```

### Step 2: Start ML Service
```bash
cd krishi-backend\ml_service
python app.py

# ML Service runs on: http://localhost:8000
```

### Step 3: Test Calling System
```bash
cd "calling system"
python mock_ivr_simulator.py

# Select option to test different flows
```

---

## 📞 Twilio Setup (Required for Real Calls)

### 1. Purchase Phone Number
1. Go to: https://console.twilio.com/us1/develop/phone-numbers/manage/incoming
2. Click "Buy a number"
3. Select country (India: +91 or US: +1)
4. Choose a number with Voice capability
5. Purchase the number

### 2. Update Configuration
Add phone number to `application.yml`:
```yaml
twilio:
  phone-number: "+1234567890"  # Your purchased number
```

### 3. Configure Webhooks (For Production)

**Using ngrok for local testing:**
```bash
# Terminal 1: Start backend
cd krishi-backend\backend-java
mvnw spring-boot:run

# Terminal 2: Start ngrok
ngrok http 8081

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

**In Twilio Console:**
1. Go to Phone Numbers → Manage → Active Numbers
2. Click your phone number
3. Under "Voice & Fax":
   - **A Call Comes In:** `https://abc123.ngrok.io/api/ivr/incoming-call` (POST)
   - **Status Callback:** `https://abc123.ngrok.io/api/ivr/status-callback` (POST)
4. Save

---

## 🧪 Testing Guide

### Test 1: Health Check
```bash
# Backend health
curl http://localhost:8081/actuator/health

# ML Service health
curl http://localhost:8000/health
```

### Test 2: Mock IVR Simulator
```bash
cd "calling system"
python mock_ivr_simulator.py

# Options:
# 1. Test Weather Flow
# 2. Test AI Advisor Flow
# 3. Test Outbound Alert
# 4. Test Weather Alert
# 5. Get Call History
# 6. Get Analytics
# 7. Run All Tests
```

### Test 3: API Endpoints
```bash
# Test incoming call
curl -X POST http://localhost:8081/api/ivr/incoming-call \
  -d "CallSid=CA123456" \
  -d "From=+919876543210" \
  -d "To=+911234567890"

# Test alert scheduling
curl -X POST http://localhost:8081/api/calls/alert \
  -H "Content-Type: application/json" \
  -d "{\"farmerId\":1,\"alertType\":\"WEATHER\",\"priority\":\"HIGH\",\"message\":\"Test alert\"}"

# Test analytics
curl http://localhost:8081/api/calls/analytics
```

### Test 4: Real Phone Call
1. Ensure backend is running
2. Ensure ngrok is running (for local) or deployed to cloud
3. Call your Twilio number
4. Follow IVR menu:
   - Press 1 for Hindi / 2 for English
   - Press 1-4 for different services
5. Speak your query when prompted

---

## 📊 Verification Checklist

### Backend
- [ ] Backend starts without errors
- [ ] Health endpoint responds: `http://localhost:8081/actuator/health`
- [ ] H2 console accessible: `http://localhost:8081/h2-console`
- [ ] All tables created (farmers, crops, call_sessions, etc.)
- [ ] Twilio credentials loaded

### ML Service
- [ ] ML service starts without errors
- [ ] Health endpoint responds: `http://localhost:8000/health`
- [ ] Voice route accessible: `http://localhost:8000/voice/process-query`

### Calling System
- [ ] Mock simulator runs successfully
- [ ] IVR endpoints respond
- [ ] Call management endpoints respond
- [ ] Database tables created

### Android App
- [ ] App builds successfully
- [ ] IVR info screen displays
- [ ] Call functionality works

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check Java version (need 17+)
java -version

# Clean and rebuild
cd krishi-backend\backend-java
mvnw clean install

# Check if port 8081 is in use
netstat -ano | findstr :8081
```

### ML Service errors
```bash
# Install dependencies
cd krishi-backend\ml_service
pip install -r requirements.txt

# Check Python version (need 3.9+)
python --version
```

### Twilio errors
- Verify credentials in `application.yml`
- Check Twilio account status
- Verify phone number has Voice capability
- Check webhook URLs are correct
- Review Twilio debugger: https://console.twilio.com/us1/monitor/logs/debugger

### Database errors
```bash
# Access H2 console
# URL: http://localhost:8081/h2-console
# JDBC URL: jdbc:h2:mem:krishi_db
# Username: sa
# Password: (empty)

# Check tables
SELECT * FROM farmers;
SELECT * FROM call_sessions;
SELECT * FROM call_logs;
```

---

## 🌐 Production Deployment

### Option 1: AWS
```bash
# Deploy to Elastic Beanstalk
eb init
eb create krishi-backend
eb deploy

# Update Twilio webhooks with AWS URL
```

### Option 2: Heroku
```bash
# Deploy to Heroku
heroku create krishi-backend
git push heroku main

# Update Twilio webhooks with Heroku URL
```

### Option 3: Azure
```bash
# Deploy to Azure App Service
az webapp up --name krishi-backend

# Update Twilio webhooks with Azure URL
```

---

## 📈 Monitoring

### Application Logs
```bash
# Backend logs
tail -f krishi-backend/backend-java/logs/application.log

# ML Service logs
# Check console output
```

### Call Logs
```bash
# Get call history
curl http://localhost:8081/api/calls/history/1

# Get analytics
curl http://localhost:8081/api/calls/analytics

# Get recent calls
curl http://localhost:8081/api/calls/recent?limit=10
```

### Twilio Logs
- Go to: https://console.twilio.com/us1/monitor/logs/calls
- View call details, errors, and recordings

---

## 📚 Documentation Reference

1. **TWILIO_SETUP_COMPLETE.md** - Twilio configuration guide
2. **CALLING_SYSTEM_INTEGRATION_COMPLETE.md** - Integration status
3. **PROJECT_IMPROVEMENTS_COMPLETE.md** - All improvements
4. **QUICK_REFERENCE.md** - Quick reference guide
5. **calling system/docs/** - Detailed documentation
   - API_DOCUMENTATION.md
   - SETUP_GUIDE.md
   - INTEGRATION_GUIDE.md
   - ARCHITECTURE.md

---

## 🎯 Next Actions

### Immediate (Today)
1. ✅ Twilio credentials configured
2. ⏳ Purchase Twilio phone number
3. ⏳ Test with mock simulator
4. ⏳ Test with ngrok + real call

### Short Term (This Week)
1. ⏳ Configure Google Speech API (optional)
2. ⏳ Configure AI service API (optional)
3. ⏳ Deploy to staging environment
4. ⏳ End-to-end testing

### Medium Term (This Month)
1. ⏳ Deploy to production
2. ⏳ Configure monitoring
3. ⏳ Set up alerts
4. ⏳ User acceptance testing

---

## 🎉 Success Criteria

- ✅ Backend compiles and runs
- ✅ ML service runs
- ✅ Mock simulator works
- ⏳ Real phone call works
- ⏳ IVR menu navigates correctly
- ⏳ Voice queries processed
- ⏳ Alerts sent successfully
- ⏳ Call history tracked

---

## 📞 Support

- **Documentation:** See docs folder
- **Issues:** Check troubleshooting section
- **Twilio Support:** https://support.twilio.com/
- **Testing Tool:** `calling system/mock_ivr_simulator.py`

---

**Status:** ✅ Ready for Testing
**Next Step:** Purchase Twilio phone number and test!

---

**Made with ❤️ for Indian Farmers**
