# Asterisk PBX Configuration & Credentials

## 🔐 SIP User Credentials

### Primary User Account
```
Username: krishi-user
Password: krishi123
Domain: localhost (or your machine IP)
Port: 5060
Transport: UDP
Context: krishi-ivr
```

## 📞 Zoiper Configuration

### Step-by-Step Setup:

1. **Download Zoiper**
   - Windows: https://www.zoiper.com/en/voip-softphone/download/current
   - Choose "Zoiper5 Free"

2. **Add SIP Account**
   ```
   Account Type: SIP
   Username: krishi-user
   Password: krishi123
   Domain: localhost
   Port: 5060
   Transport: UDP
   ```

3. **Advanced Settings** (if needed)
   ```
   STUN: Disabled
   Outbound Proxy: (leave empty)
   Registration: Enabled
   Keep-alive: 30 seconds
   ```

4. **Audio Codecs** (in order)
   - ulaw (G.711u)
   - alaw (G.711a)
   - GSM

5. **Network Settings**
   ```
   Local Port: 5060
   RTP Port Range: 10000-10099
   ```

## 🎯 IVR Menu Options

### Dial 's' to access main menu:

```
Press 1: Weather Information
Press 2: Crop Advice
Press 3: Disease Identification Help
Press 4: AI Agricultural Advisor
Press 9: Repeat Menu
```

## 🔧 Docker Configuration

### Container Details:
```yaml
Container Name: krishi-asterisk
Image: andrius/asterisk:latest
Ports:
  - 5060:5060/tcp (SIP TCP)
  - 5060:5060/udp (SIP UDP)
  - 8088:8088/tcp (HTTP)
  - 10000-10099:10000-10099/udp (RTP)
```

### Volume Mounts:
```
./asterisk/config:/etc/asterisk
./asterisk/sounds:/var/lib/asterisk/sounds
./asterisk/recordings:/var/spool/asterisk/recording
```

## 📁 Configuration Files

### 1. sip.conf
**Location**: `asterisk/config/sip.conf`
**Purpose**: SIP user configuration
**Key Settings**:
- Bind Port: 5060
- Transport: UDP
- Codecs: ulaw, alaw, gsm
- NAT: force_rport,comedia

### 2. extensions.conf
**Location**: `asterisk/config/extensions.conf`
**Purpose**: IVR dialplan
**Context**: krishi-ivr
**Backend URL**: http://host.docker.internal:8081

### 3. asterisk.conf
**Location**: `asterisk/config/asterisk.conf`
**Purpose**: Main Asterisk configuration
**Directories**: Standard Asterisk paths

### 4. logger.conf
**Location**: `asterisk/config/logger.conf`
**Purpose**: Logging configuration
**Log Level**: notice, warning, error

### 5. modules.conf
**Location**: `asterisk/config/modules.conf`
**Purpose**: Module loading
**Autoload**: yes

## 🚀 Quick Start Commands

### Rebuild Asterisk:
```bash
REBUILD_ASTERISK.bat
```

### Start Asterisk:
```bash
docker-compose -f docker-compose-asterisk.yml up -d
```

### Stop Asterisk:
```bash
docker-compose -f docker-compose-asterisk.yml down
```

### View Logs:
```bash
docker logs krishi-asterisk -f
```

### Check SIP Peers:
```bash
docker exec krishi-asterisk asterisk -rx "sip show peers"
```

### Check SIP Registry:
```bash
docker exec krishi-asterisk asterisk -rx "sip show registry"
```

### Reload Configuration:
```bash
docker exec krishi-asterisk asterisk -rx "sip reload"
docker exec krishi-asterisk asterisk -rx "dialplan reload"
```

## 🧪 Testing

### Test 1: Container Running
```bash
docker ps | findstr krishi-asterisk
```
**Expected**: Container status "Up"

### Test 2: SIP Port Open
```bash
netstat -an | findstr 5060
```
**Expected**: Port 5060 listening

### Test 3: Register with Zoiper
1. Open Zoiper
2. Account should show "Registered" (green)
3. If red, check credentials and network

### Test 4: Make Test Call
1. In Zoiper, dial: `s`
2. Should hear: "Welcome to Krishi Agriculture Support System"
3. Press 1-4 to test menu options

### Test 5: Backend Connection
```bash
curl http://localhost:8081/agi/weather
```
**Expected**: AGI response or 200 OK

## 🐛 Troubleshooting

### Issue: Zoiper shows "Registration Failed"
**Solutions**:
1. Check Asterisk is running: `docker ps`
2. Verify credentials: username=krishi-user, password=krishi123
3. Check firewall: Allow UDP 5060
4. Try using machine IP instead of localhost
5. Check logs: `docker logs krishi-asterisk`

### Issue: "408 Request Timeout"
**Solutions**:
1. Ensure backend is running on port 8081
2. Check AGI endpoints are accessible
3. Verify host.docker.internal resolves
4. Check extensions.conf syntax

### Issue: No Audio
**Solutions**:
1. Check RTP ports 10000-10099 are open
2. Verify codec compatibility (ulaw/alaw)
3. Check NAT settings in sip.conf
4. Enable STUN in Zoiper if behind NAT

### Issue: Container Keeps Restarting
**Solutions**:
1. Check logs: `docker logs krishi-asterisk`
2. Verify config files syntax
3. Ensure all required files exist
4. Check file permissions

## 🔒 Security Notes

### Current Setup (Development):
- ✅ Simple password (krishi123)
- ✅ Single user account
- ✅ Local network only
- ⚠️ No encryption (SIP)
- ⚠️ No authentication for AGI

### Production Recommendations:
- [ ] Use strong passwords (16+ characters)
- [ ] Enable TLS/SRTP encryption
- [ ] Implement fail2ban for brute force protection
- [ ] Use IP whitelisting
- [ ] Enable SIP authentication
- [ ] Secure AGI endpoints with API keys
- [ ] Use VPN for remote access

## 📊 Network Ports

| Port | Protocol | Purpose |
|------|----------|---------|
| 5060 | TCP/UDP | SIP signaling |
| 8088 | TCP | HTTP/WebSocket |
| 10000-10099 | UDP | RTP media streams |

## 🎤 Audio Files

### Required Sound Files:
- `welcome.gsm` - Welcome message
- `ivr-menu.gsm` - Main menu
- `weather-info.gsm` - Weather option
- `crop-advice.gsm` - Crop advice option
- `disease-help.gsm` - Disease help option
- `ai-advisor.gsm` - AI advisor option
- `invalid.gsm` - Invalid option
- `timeout.gsm` - Timeout message

### Location:
`asterisk/sounds/`

### Format:
- Codec: GSM
- Sample Rate: 8000 Hz
- Channels: Mono

## 📝 Complete Credentials Summary

```
===========================================
ASTERISK PBX CREDENTIALS
===========================================

SIP Account:
  Username: krishi-user
  Password: krishi123
  Domain: localhost
  Port: 5060

Container:
  Name: krishi-asterisk
  Image: andrius/asterisk:latest

Network:
  SIP: 5060 (TCP/UDP)
  HTTP: 8088
  RTP: 10000-10099 (UDP)

Backend:
  URL: http://host.docker.internal:8081
  AGI Endpoints:
    - /agi/weather
    - /agi/crop
    - /agi/disease
    - /agi/ai

IVR Extension: s
===========================================
```

## ✅ Setup Checklist

- [ ] Docker installed and running
- [ ] Configuration files created
- [ ] Asterisk container started
- [ ] Container status: Up
- [ ] Zoiper installed
- [ ] SIP account configured in Zoiper
- [ ] Registration successful (green)
- [ ] Backend running on port 8081
- [ ] Test call successful
- [ ] All menu options working

## 🚀 Ready to Use!

Run `REBUILD_ASTERISK.bat` to set everything up automatically.
