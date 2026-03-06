# ✅ Twilio Configuration Complete

## Credentials Added
- **Account SID:** ACd8dae1019fb53b9f509be3d51f153b88
- **Auth Token:** bfcb3e0fcb856b9ebcae88b86718f6a7
- **Status:** ✅ Configured in application.yml

## Next Steps

### 1. Get Twilio Phone Number
1. Go to: https://console.twilio.com/us1/develop/phone-numbers/manage/incoming
2. Buy a phone number with Voice capability
3. Copy the phone number
4. Update in `application.yml`:
   ```yaml
   twilio:
     phone-number: "+1XXXXXXXXXX"
   ```

### 2. Configure Webhooks

After deploying your backend, configure these webhooks in Twilio Console:

**For your Twilio phone number:**
- **Voice & Fax → Configure**
- **A Call Comes In:** 
  - URL: `https://your-domain.com/api/ivr/incoming-call`
  - Method: `POST`
- **Status Callback URL:**
  - URL: `https://your-domain.com/api/ivr/status-callback`
  - Method: `POST`

### 3. Test Locally with ngrok

For local testing:
```bash
# Install ngrok: https://ngrok.com/download

# Start your backend
cd krishi-backend/backend-java
mvn spring-boot:run

# In another terminal, start ngrok
ngrok http 8081

# Copy the ngrok URL (e.g., https://abc123.ngrok.io)
# Update Twilio webhooks with:
# https://abc123.ngrok.io/api/ivr/incoming-call
```

### 4. Test the System

**Option A: Real Phone Call**
```
1. Call your Twilio number
2. Follow IVR menu
3. Test each option
```

**Option B: Mock Simulator**
```bash
cd "calling system"
python mock_ivr_simulator.py
```

### 5. Verify Configuration

```bash
# Check if Twilio is initialized
curl http://localhost:8081/actuator/health

# Test incoming call endpoint
curl -X POST http://localhost:8081/api/ivr/incoming-call \
  -d "CallSid=CA123456" \
  -d "From=+919876543210" \
  -d "To=+911234567890"
```

## Quick Commands

### Start Backend
```bash
cd krishi-backend/backend-java
mvn spring-boot:run
```

### Test with Mock Simulator
```bash
cd "calling system"
python mock_ivr_simulator.py
```

### Make Test Call
```bash
# Schedule an alert call
curl -X POST http://localhost:8081/api/calls/alert \
  -H "Content-Type: application/json" \
  -d '{
    "farmerId": 1,
    "alertType": "WEATHER",
    "priority": "HIGH",
    "message": "Heavy rain expected tomorrow"
  }'
```

## Troubleshooting

### Issue: Twilio authentication fails
- Verify Account SID and Auth Token are correct
- Check for extra spaces in configuration
- Restart the backend after updating credentials

### Issue: Webhooks not working
- Ensure backend is publicly accessible (use ngrok for local)
- Verify webhook URLs are correct in Twilio Console
- Check webhook method is POST
- Review backend logs for errors

### Issue: Calls not connecting
- Verify phone number has Voice capability
- Check webhook configuration
- Ensure backend is running
- Review Twilio debugger: https://console.twilio.com/us1/monitor/logs/debugger

## Resources

- **Twilio Console:** https://console.twilio.com/
- **Phone Numbers:** https://console.twilio.com/us1/develop/phone-numbers/manage/incoming
- **Debugger:** https://console.twilio.com/us1/monitor/logs/debugger
- **Documentation:** https://www.twilio.com/docs/voice

## Status

- [x] Twilio credentials configured
- [ ] Phone number purchased
- [ ] Webhooks configured
- [ ] Local testing with ngrok
- [ ] Real phone call test
- [ ] Production deployment

---

**Next:** Purchase a Twilio phone number and configure webhooks!
