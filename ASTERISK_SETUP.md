# 🎙️ Asterisk Telephony System - Setup Complete

## ✅ What's Configured

**Asterisk PBX** - Free, self-hosted telephony system
- No Twilio costs
- Full control over calls
- Works offline
- Can connect to GSM gateways for real calls

## 🚀 Quick Start

### 1. Start Asterisk with Docker
```bash
docker-compose -f docker-compose-asterisk.yml up -d
```

### 2. Verify Asterisk is Running
```bash
docker ps
# Should show: krishi-asterisk container running
```

### 3. Start Backend
```bash
cd krishi-backend\backend-java
mvnw.cmd spring-boot:run
```

## 📞 Test with SIP Phone

### Install Zoiper (Free SIP Phone)
1. Download: https://www.zoiper.com/en/voip-softphone/download/current
2. Install and open Zoiper

### Configure SIP Account
- **Username:** krishi-user
- **Password:** krishi123
- **Domain:** localhost:5060
- **Protocol:** SIP

### Make Test Call
1. In Zoiper, dial: **s** (starts IVR)
2. Press:
   - **1** → Weather Information
   - **2** → Crop Advice
   - **3** → Disease Help
   - **4** → AI Advisor
   - **9** → Repeat Menu

## 🔌 Ports Used

- **5060** - SIP signaling
- **10000-10099** - RTP media (voice)
- **8088** - HTTP/WebSocket
- **8081** - Backend API

## 📁 Configuration Files

```
asterisk/
├── config/
│   ├── sip.conf          # SIP users
│   ├── extensions.conf   # IVR dialplan
│   └── asterisk.conf     # Main config
├── sounds/               # Custom audio files
└── recordings/           # Call recordings
```

## 🎯 IVR Flow

```
Call → Answer
  ↓
Welcome Message
  ↓
Main Menu:
  1 → Weather (AGI: /agi/weather)
  2 → Crop Advice (AGI: /agi/crop)
  3 → Disease Help (AGI: /agi/disease)
  4 → AI Advisor (AGI: /agi/ai)
  9 → Repeat Menu
```

## 🔧 Backend Integration

### AGI Endpoints (Asterisk Gateway Interface)
- `POST /agi/weather` - Weather information
- `POST /agi/crop` - Crop advice
- `POST /agi/disease` - Disease diagnosis
- `POST /agi/ai` - AI advisor

### How It Works
1. Farmer calls SIP number
2. Asterisk answers and plays IVR menu
3. Farmer presses option (1-4)
4. Asterisk calls backend AGI endpoint
5. Backend returns response
6. Asterisk plays audio to farmer

## 📊 Advantages Over Twilio

| Feature | Asterisk | Twilio |
|---------|----------|--------|
| Cost | Free | Pay per call |
| Control | Full | Limited |
| Offline | Yes | No |
| Customization | Complete | Limited |
| GSM Gateway | Yes | No |
| Rural Deployment | Easy | Requires internet |

## 🌐 Production Deployment

### Option 1: Local Server + GSM Gateway
```
Asterisk → GSM Gateway → Mobile Network → Farmers
```

### Option 2: VoIP Provider
```
Asterisk → SIP Trunk → Phone Network → Farmers
```

### Option 3: Cloud Deployment
```
Asterisk (Docker) → Cloud Server → Internet → Farmers
```

## 🔊 Add Custom Audio

### Text-to-Speech (TTS)
```bash
# Install festival TTS
docker exec -it krishi-asterisk bash
apt-get update && apt-get install festival
```

### Record Custom Messages
```bash
# Place .wav files in:
asterisk/sounds/
```

### Audio Format
- **Format:** WAV
- **Sample Rate:** 8000 Hz
- **Channels:** Mono
- **Codec:** PCM 16-bit

## 🛠️ Useful Commands

### Check Asterisk Status
```bash
docker exec -it krishi-asterisk asterisk -rx "core show version"
```

### View Active Calls
```bash
docker exec -it krishi-asterisk asterisk -rx "core show channels"
```

### Reload Configuration
```bash
docker exec -it krishi-asterisk asterisk -rx "dialplan reload"
docker exec -it krishi-asterisk asterisk -rx "sip reload"
```

### View Logs
```bash
docker logs -f krishi-asterisk
```

## 🐛 Troubleshooting

### Can't Connect with Zoiper
- Check Docker container is running
- Verify port 5060 is not blocked
- Check firewall settings

### No Audio
- Verify RTP ports 10000-10099 are open
- Check NAT settings in sip.conf

### Backend Not Responding
- Ensure backend is running on port 8081
- Check AGI endpoints are accessible
- Verify host.docker.internal resolves

## 📱 Connect Real Phones

### GSM Gateway (For Rural Areas)
1. Buy GSM gateway (e.g., Dinstar, Yeastar)
2. Insert SIM cards
3. Configure SIP trunk in Asterisk
4. Farmers call the SIM number

### SIP Trunk Provider (For Internet)
1. Sign up with provider (e.g., Twilio, Plivo)
2. Get SIP credentials
3. Configure trunk in sip.conf
4. Get phone number from provider

## 🎉 Benefits for Farmers

✅ **Free calls** (if using local GSM gateway)
✅ **Works offline** (local deployment)
✅ **No smartphone needed**
✅ **Local language support**
✅ **24/7 availability**
✅ **AI-powered advice**

## 📚 Next Steps

1. ✅ Start Asterisk: `docker-compose -f docker-compose-asterisk.yml up -d`
2. ✅ Start Backend: `mvnw.cmd spring-boot:run`
3. ✅ Install Zoiper and configure SIP account
4. ✅ Make test call and navigate IVR
5. ⏳ Add custom audio messages
6. ⏳ Connect GSM gateway for real calls
7. ⏳ Deploy to production server

---

**Status:** ✅ Ready to Use
**Cost:** $0 (Free & Open Source)
**Deployment:** Docker-based (Easy)
