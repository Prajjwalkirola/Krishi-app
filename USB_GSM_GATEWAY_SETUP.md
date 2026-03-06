# AI GSM Call Gateway Setup (No Twilio / No Asterisk)

This setup uses:
- Android phone with active SIM
- USB + ADB for call state and call control
- Local Python gateway (`gateway_server.py`)
- Existing ML backend (`/farmer-query`)
- Android native TTS bridge broadcast (no MP3 push playback)

## 1. Phone Setup
1. Enable Developer Options.
2. Enable USB Debugging.
3. Connect phone to PC via USB.
4. On phone, allow USB debugging for your computer.

## 2. Install PC Dependencies
```bash
pip install -r requirements-gsm-gateway.txt
```

Install ADB (Android Platform Tools) and ensure `adb` is in PATH.

## 3. Configure Environment
```bash
copy .env.gsm-gateway.example .env.gsm-gateway
```

Update `.env.gsm-gateway` if needed, especially:
- `BACKEND_QUERY_URL`
- `ADB_SERIAL` (if multiple phones connected)
- `MIC_DEVICE_INDEX` (if default mic is not correct)
- `PHONE_PLAYER_PACKAGE` (to avoid "Open with" chooser)
- `SPEAKER_TAP_X`, `SPEAKER_TAP_Y` (optional speaker-button tap fallback)

## 4. Start Backend Services
- Start ML service on `http://localhost:8000`
- Ensure endpoint `POST /farmer-query` is reachable

Quick check:
```bash
curl -X POST http://localhost:8000/farmer-query ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"गेहूं में पीला रोग क्या करें\",\"language\":\"hi\"}"
```

## 5. Install Android App (TTS Bridge Receiver)
Build and install the updated Flutter APK so receiver `com.krishi.voice.SPEAK` exists:
```bash
cd "android applications"
flutter build apk --debug
adb install -r build/app/outputs/flutter-apk/app-debug.apk
```

## 6. Run Gateway
```bash
python gateway_server.py --check
python gateway_server.py --list-mics
python gateway_server.py
```

If precheck shows `unauthorized`, unlock phone and accept the USB debugging prompt.

## 7. Call Flow
1. Farmer calls SIM in USB-connected Android.
2. Gateway reads `RINGING` from logcat.
3. Gateway auto-answers.
4. Farmer speaks question.
5. Query is sent to backend AI.
6. Reply is converted to real-time phone TTS through broadcast `com.krishi.voice.SPEAK`.
7. AI response is spoken live in chunks during active call.
8. Gateway asks if another question is needed, else ends call.

## 8. Important Audio Note
Android call-audio routing differs by device/ROM. For best reliability:
- Keep phone on speaker mode during call.
- Keep phone mic/speaker physically near capture/playback path if needed.
- For production-grade full-duplex audio, use a tested hardware audio bridge or a custom Android companion app.

## 9. Run 24x7
Use Task Scheduler (Windows) or systemd (Linux) to keep:
```bash
python gateway_server.py
```
