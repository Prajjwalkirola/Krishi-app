# Calling System API Documentation

## Base URL
```
http://localhost:8081/api
```

## IVR Endpoints (Twilio Webhooks)

### 1. Incoming Call Handler
**Endpoint:** `POST /ivr/incoming-call`

**Description:** Entry point for all incoming calls

**Parameters:**
- `CallSid` (string): Unique call identifier
- `From` (string): Caller's phone number
- `To` (string): Called number

**Response:** TwiML XML

**Example:**
```bash
curl -X POST http://localhost:8081/api/ivr/incoming-call \
  -d "CallSid=CA123456" \
  -d "From=+919876543210" \
  -d "To=+911234567890"
```

---

### 2. Language Selection
**Endpoint:** `POST /ivr/language`

**Parameters:**
- `CallSid` (string): Call identifier
- `Digits` (string): Selected language (1=Hindi, 2=English)

**Response:** TwiML XML with main menu

---

### 3. Main Menu Handler
**Endpoint:** `POST /ivr/menu`

**Parameters:**
- `CallSid` (string): Call identifier
- `Digits` (string): Menu selection
  - 1 = Weather Information
  - 2 = Crop Advice
  - 3 = Disease Help
  - 4 = AI Voice Advisor
  - 9 = Repeat Menu

**Response:** TwiML XML

---

### 4. Weather Response
**Endpoint:** `POST /ivr/weather-response`

**Parameters:**
- `CallSid` (string): Call identifier
- `SpeechResult` (string): Spoken location

**Response:** TwiML XML with weather information

---

### 5. AI Advisor Response
**Endpoint:** `POST /ivr/ai-response`

**Parameters:**
- `CallSid` (string): Call identifier
- `SpeechResult` (string): Farmer's voice query

**Response:** TwiML XML with AI-generated advice

---

### 6. Alert Message Playback
**Endpoint:** `GET /ivr/alert-message`

**Parameters:**
- `alertId` (long): Alert ID

**Response:** TwiML XML with alert message

---

### 7. Call Status Callback
**Endpoint:** `POST /ivr/status-callback`

**Parameters:**
- `CallSid` (string): Call identifier
- `CallStatus` (string): Call status (completed, failed, etc.)

**Response:** OK

---

## Call Management Endpoints

### 1. Get Call History
**Endpoint:** `GET /calls/history/{farmerId}`

**Description:** Get call history for a specific farmer

**Response:**
```json
[
  {
    "id": 1,
    "callSid": "CA123456",
    "phoneNumber": "+919876543210",
    "callType": "INBOUND",
    "callPurpose": "WEATHER",
    "status": "COMPLETED",
    "duration": 120,
    "callTime": "2024-01-15T10:30:00",
    "summary": "Weather inquiry"
  }
]
```

---

### 2. Get Recent Calls
**Endpoint:** `GET /calls/recent?limit=10`

**Description:** Get recent calls across all farmers

**Response:** Array of call logs

---

### 3. Schedule Alert Call
**Endpoint:** `POST /calls/alert`

**Description:** Schedule an outbound alert call

**Request Body:**
```json
{
  "farmerId": 1,
  "alertType": "WEATHER",
  "priority": "HIGH",
  "message": "Heavy rain expected tomorrow. Protect your crops.",
  "scheduledTime": "2024-01-15T18:00:00"
}
```

**Response:**
```json
{
  "success": true,
  "alertId": 123,
  "status": "PENDING",
  "message": "Alert scheduled successfully"
}
```

---

### 4. Send Weather Alert
**Endpoint:** `POST /calls/weather-alert`

**Description:** Send weather alert to all farmers in a location

**Parameters:**
- `location` (string): Location name
- `message` (string): Alert message

**Example:**
```bash
curl -X POST "http://localhost:8081/api/calls/weather-alert?location=Delhi&message=Heavy+rain+expected"
```

**Response:**
```json
{
  "success": true,
  "message": "Weather alerts sent to farmers in Delhi"
}
```

---

### 5. Send Pest Alert
**Endpoint:** `POST /calls/pest-alert`

**Description:** Send pest outbreak alert

**Parameters:**
- `location` (string): Location name
- `message` (string): Alert message

---

### 6. Get Call Analytics
**Endpoint:** `GET /calls/analytics`

**Description:** Get call statistics and analytics

**Response:**
```json
{
  "totalCalls": 150,
  "inboundCalls": 120,
  "outboundCalls": 30,
  "averageDuration": 95.5
}
```

---

### 7. Retry Failed Alerts
**Endpoint:** `POST /calls/retry-failed`

**Description:** Manually trigger retry of failed alert calls

**Response:**
```json
{
  "success": true,
  "message": "Retrying failed alerts"
}
```

---

## Alert Types

- `WEATHER` - Weather-related alerts
- `PEST` - Pest outbreak alerts
- `DISEASE` - Disease outbreak alerts
- `IRRIGATION` - Irrigation reminders
- `HARVEST` - Harvest time alerts

## Priority Levels

- `HIGH` - Immediate attention required
- `MEDIUM` - Important but not urgent
- `LOW` - Informational

## Call Status

- `PENDING` - Alert scheduled but not sent
- `SENT` - Call initiated
- `ANSWERED` - Farmer answered the call
- `NO_ANSWER` - Farmer didn't answer
- `FAILED` - Call failed
- `COMPLETED` - Call completed successfully

## Error Codes

- `400` - Bad request (invalid parameters)
- `404` - Resource not found (farmer/alert not found)
- `500` - Internal server error

## Testing

Use the mock IVR simulator for local testing:
```bash
cd calling system
python mock_ivr_simulator.py
```

## Twilio Configuration

Configure Twilio webhooks to point to your endpoints:
- Voice URL: `https://your-domain.com/api/ivr/incoming-call`
- Status Callback: `https://your-domain.com/api/ivr/status-callback`

## Rate Limits

- Inbound calls: No limit
- Outbound calls: 100 per minute
- API calls: 1000 per hour
