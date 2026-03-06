# Calling System Integration Checklist

## Pre-Integration Checklist

- [ ] Java 17+ installed
- [ ] Maven installed
- [ ] Backend project accessible
- [ ] Database running (PostgreSQL or H2)
- [ ] Git repository backed up

## File Integration Checklist

### Models (4 files)
- [ ] CallSession.java copied to `model/`
- [ ] CallLog.java copied to `model/`
- [ ] VoiceQuery.java copied to `model/`
- [ ] CallAlert.java copied to `model/`

### Repositories (4 files)
- [ ] CallSessionRepository.java copied to `repository/`
- [ ] CallLogRepository.java copied to `repository/`
- [ ] VoiceQueryRepository.java copied to `repository/`
- [ ] CallAlertRepository.java copied to `repository/`

### Services (4 files)
- [ ] `service/call/` directory created
- [ ] CallService.java copied to `service/call/`
- [ ] SpeechService.java copied to `service/call/`
- [ ] AIAdvisorService.java copied to `service/call/`
- [ ] OutboundCallService.java copied to `service/call/`

### Controllers (2 files)
- [ ] EnhancedIVRController.java copied to `controller/`
- [ ] CallController.java copied to `controller/`

### DTOs (4 files)
- [ ] `dto/call/` directory created
- [ ] IncomingCallDTO.java copied to `dto/call/`
- [ ] SpeechInputDTO.java copied to `dto/call/`
- [ ] AlertCallRequestDTO.java copied to `dto/call/`
- [ ] CallResponseDTO.java copied to `dto/call/`

### Utilities (1 file)
- [ ] TwiMLHelper.java copied to `util/`

### Configuration (1 file)
- [ ] CallScheduler.java copied to `scheduler/`

## Code Modifications Checklist

### Farmer Model Updates
- [ ] Added `language` field to Farmer entity
- [ ] Added getter/setter for language field
- [ ] Database migration created (if needed)

### FarmerRepository Updates
- [ ] Added `findByLocation(String location)` method
- [ ] Added `findByPhoneNumber(String phoneNumber)` method

### Application Configuration
- [ ] Updated `application.yml` with Twilio config
- [ ] Updated `application.yml` with Google Speech config
- [ ] Updated `application.yml` with AI service config
- [ ] Updated `application.yml` with app base URL
- [ ] Environment variables configured (if using .env)

### Dependencies
- [ ] Twilio SDK dependency present in pom.xml
- [ ] Google Cloud Speech dependency added (optional)
- [ ] Google Cloud TTS dependency added (optional)
- [ ] All dependencies resolved

## Build & Compilation Checklist

- [ ] Project compiles without errors: `mvn clean compile`
- [ ] All tests pass: `mvn test`
- [ ] Project builds successfully: `mvn clean install`
- [ ] No compilation warnings (critical ones)

## Database Checklist

- [ ] Database connection configured
- [ ] Database accessible
- [ ] Tables created automatically (JPA)
- [ ] Verify `call_sessions` table exists
- [ ] Verify `call_logs` table exists
- [ ] Verify `voice_queries` table exists
- [ ] Verify `call_alerts` table exists

## Service Account Setup Checklist

### Twilio Setup
- [ ] Twilio account created
- [ ] Account SID obtained
- [ ] Auth Token obtained
- [ ] Phone number purchased
- [ ] Phone number has Voice capability
- [ ] Webhook URLs configured (after deployment)

### Google Cloud Setup (Optional)
- [ ] Google Cloud project created
- [ ] Speech-to-Text API enabled
- [ ] Text-to-Speech API enabled
- [ ] API credentials created
- [ ] Service account key downloaded

### AI Service Setup
- [ ] AI service selected (Gemini/OpenAI)
- [ ] API key obtained
- [ ] API key configured in application.yml

## Testing Checklist

### Local Testing
- [ ] Application starts without errors
- [ ] Health endpoint accessible: `GET /actuator/health`
- [ ] IVR endpoints accessible
- [ ] Call management endpoints accessible

### Mock Testing
- [ ] Mock IVR simulator runs: `python mock_ivr_simulator.py`
- [ ] Test incoming call simulation
- [ ] Test weather flow
- [ ] Test AI advisor flow
- [ ] Test alert scheduling

### API Testing
- [ ] Test incoming call endpoint
- [ ] Test language selection endpoint
- [ ] Test menu navigation endpoint
- [ ] Test alert scheduling endpoint
- [ ] Test call history endpoint
- [ ] Test analytics endpoint

### Database Testing
- [ ] CallSession records created
- [ ] CallLog records created
- [ ] VoiceQuery records created (if applicable)
- [ ] CallAlert records created

## Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Configuration reviewed
- [ ] Secrets secured (not in code)
- [ ] Database backup created
- [ ] Deployment plan documented

### Deployment
- [ ] Application deployed to server
- [ ] Database migrations run
- [ ] Environment variables set
- [ ] SSL certificate configured
- [ ] Public URL accessible

### Post-Deployment
- [ ] Application health check passes
- [ ] Twilio webhooks updated with production URL
- [ ] Test call made successfully
- [ ] Logs monitored for errors
- [ ] Performance metrics checked

## Twilio Webhook Configuration

- [ ] Voice URL set: `https://your-domain.com/api/ivr/incoming-call`
- [ ] Voice URL method: POST
- [ ] Status Callback URL set: `https://your-domain.com/api/ivr/status-callback`
- [ ] Status Callback method: POST
- [ ] Webhooks tested with real calls

## Security Checklist

- [ ] API keys not in source code
- [ ] Environment variables used for secrets
- [ ] Twilio signature validation enabled
- [ ] Rate limiting configured
- [ ] HTTPS enabled in production
- [ ] Database credentials secured
- [ ] Call recordings encrypted (if enabled)
- [ ] PII data protected

## Monitoring Checklist

- [ ] Application logs configured
- [ ] Error tracking enabled
- [ ] Performance monitoring enabled
- [ ] Call success rate tracked
- [ ] Alert system configured
- [ ] Database monitoring enabled

## Documentation Checklist

- [ ] API documentation reviewed
- [ ] Setup guide reviewed
- [ ] Integration guide reviewed
- [ ] Architecture document reviewed
- [ ] Team trained on system
- [ ] Support process documented

## Validation Checklist

### Functional Validation
- [ ] Incoming calls work
- [ ] Language selection works
- [ ] Weather information works
- [ ] Crop advice works
- [ ] Disease help works
- [ ] AI advisor works
- [ ] Outbound alerts work
- [ ] Call history accessible
- [ ] Analytics working

### Non-Functional Validation
- [ ] Response time acceptable (<2s)
- [ ] Call quality good
- [ ] Speech recognition accurate
- [ ] TTS voice clear
- [ ] System handles concurrent calls
- [ ] Error handling works
- [ ] Retry logic works

## Rollback Plan

- [ ] Backup of previous version available
- [ ] Rollback procedure documented
- [ ] Database rollback script ready
- [ ] Twilio webhook rollback plan ready

## Sign-Off

### Development Team
- [ ] Code reviewed
- [ ] Tests completed
- [ ] Documentation updated
- [ ] Signed off by: _________________ Date: _______

### QA Team
- [ ] Functional testing completed
- [ ] Integration testing completed
- [ ] Performance testing completed
- [ ] Signed off by: _________________ Date: _______

### DevOps Team
- [ ] Deployment completed
- [ ] Monitoring configured
- [ ] Backups configured
- [ ] Signed off by: _________________ Date: _______

### Product Owner
- [ ] Features validated
- [ ] User acceptance completed
- [ ] Ready for production
- [ ] Signed off by: _________________ Date: _______

## Post-Integration Tasks

- [ ] Monitor logs for 24 hours
- [ ] Check error rates
- [ ] Verify call success rate
- [ ] Collect user feedback
- [ ] Document lessons learned
- [ ] Plan next iteration

## Support & Maintenance

- [ ] Support team trained
- [ ] Escalation process defined
- [ ] Maintenance schedule created
- [ ] Backup schedule verified
- [ ] Disaster recovery plan tested

---

## Quick Commands Reference

### Build
```bash
mvn clean install
```

### Run
```bash
mvn spring-boot:run
```

### Test
```bash
python mock_ivr_simulator.py
```

### Check Logs
```bash
tail -f logs/application.log
```

### Database Check
```sql
SELECT COUNT(*) FROM call_sessions;
SELECT COUNT(*) FROM call_logs;
SELECT COUNT(*) FROM call_alerts;
```

---

**Integration Status:** ⬜ Not Started | 🟡 In Progress | ✅ Completed

**Last Updated:** _______________

**Updated By:** _______________
