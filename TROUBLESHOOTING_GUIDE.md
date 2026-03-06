# Krishi App - Troubleshooting Guide

## Camera & Image Capture Issues

### Issue: "Camera permission denied"
**Symptoms:** App crashes when trying to open camera
**Root Cause:** Android permissions not granted
**Solutions:**
1. Grant camera permission in app settings (Settings > Apps > Krishi App > Permissions > Camera)
2. Verify AndroidManifest.xml has:
   ```xml
   <uses-permission android:name="android.permission.CAMERA"/>
   ```
3. Restart the app
4. For Android 6.0+, runtime permissions are required. Check if app requests them.

### Issue: "Cannot pick image from gallery"
**Symptoms:** Gallery picker fails or closes
**Root Cause:** Storage permission not granted or image_picker not properly initialized
**Solutions:**
1. Grant READ_EXTERNAL_STORAGE permission
2. Ensure image_picker dependency is installed: `flutter pub get`
3. Run `flutter clean` and rebuild
4. Check Android SDK version compatibility (API 21+)

### Issue: "Image is blurry or unclear"
**Symptoms:** Disease detection gives low confidence
**Root Cause:** Poor image quality
**Solutions:**
1. Take photo in good lighting
2. Hold device steady while photographing
3. Focus on affected area
4. Zoom in on the diseased leaf
5. Clean camera lens

## Backend Communication Issues

### Issue: "Cannot connect to backend"
**Symptoms:** 
- App shows "HTTP Error 10.0.2.2:8081"
- All API calls fail with connection timeout
**Root Cause:** 
- Backend service not running
- Wrong port number
- Network/firewall blocking
**Solutions:**
1. Verify backend is running:
   ```bash
   cd d:\project\krishi-backend\backend-java
   .\mvnw.cmd spring-boot:run
   ```
2. Check if backend started successfully:
   ```bash
   curl http://localhost:8081/api/health
   ```
3. Verify 10.0.2.2 is used for Android Emulator (correct, cannot change)
4. If using physical device, replace 10.0.2.2 with your machine's IP:
   ```bash
   ipconfig  # Windows
   # Look for "IPv4 Address" (e.g., 192.168.1.100)
   ```
5. Check firewall settings on Windows
6. Restart Android Emulator and app

### Issue: "401 Unauthorized" on protected endpoints
**Symptoms:** API returns 401 even with valid credentials
**Root Cause:** JWT token missing or expired
**Solutions:**
1. Ensure user is logged in first
2. Check token is being sent in Authorization header
3. Verify JWT secret is same in backend and app
4. Check token expiration time
5. Try logging out and logging back in

### Issue: "API returns 500 error"
**Symptoms:** Backend returns "Internal Server Error"
**Root Cause:** Backend bug or unhandled exception
**Solutions:**
1. Check backend logs:
   - Look for error messages in Maven console
   - Check database connection
   - Verify ML Service is running (if endpoint calls ML)
2. Run integration test:
   ```bash
   python d:\project\integration_test_suite.py
   ```
3. Restart backend service
4. Check application.yml configuration

### Issue: "CORS error"
**Symptoms:** Browser/app shows CORS policy blocking request
**Root Cause:** Backend CORS not properly configured
**Solutions:**
1. Verify SecurityConfig.java has CORS configuration:
   ```java
   configuration.setAllowedOrigins(List.of(
       "http://10.0.2.2:8081", 
       "http://localhost:8000",
       ...
   ));
   ```
2. Check that OPTIONS requests are allowed
3. Verify allowed headers include "Content-Type"
4. Restart backend service

## ML Service & Disease Detection Issues

### Issue: "Disease detection API timeout"
**Symptoms:** 
- "Error analyzing image: timeout"
- Takes >30 seconds to get response
**Root Cause:**
- ML model inference is slow
- ML Service not running
- Large image file
**Solutions:**
1. Verify ML Service is running:
   ```bash
   curl http://localhost:8000/health
   ```
2. Start ML Service:
   ```bash
   cd d:\project\krishi-backend\ml_service
   python app.py
   ```
3. Reduce image quality in camera_preview_screen.dart:
   ```dart
   imageQuality: 75,  // Instead of 85
   ```
4. Increase timeout in disease_detection_service.dart:
   ```dart
   .timeout(const Duration(seconds: 60));  // Instead of 30
   ```
5. Check TensorFlow model is loaded:
   - Look for "Model loaded" in ML Service logs

### Issue: "ML Service fails to start"
**Symptoms:**
- ImportError or ModuleNotFoundError
- Port 8000 already in use
**Root Cause:**
- Missing Python dependencies
- Port conflict
- TensorFlow not properly installed
**Solutions:**
1. Install dependencies:
   ```bash
   cd d:\project\krishi-backend\ml_service
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
2. Check TensorFlow installation:
   ```bash
   python -c "import tensorflow; print(tensorflow.__version__)"
   ```
3. Kill process on port 8000:
   ```bash
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```
4. Check requirements.txt for tensorflow version compatibility with Python version

### Issue: "Disease detection gives wrong results"
**Symptoms:**
- Disease name incorrect
- Confidence too high/low
**Root Cause:**
- Model not trained well
- Using mock detection logic
- Image preprocessing issue
**Solutions:**
1. Check if using actual model or mock:
   - Look for `_mock_disease_detection()` in routes/disease.py
   - Replace with actual model inference
2. Improve image quality:
   - Better lighting
   - Closer focus on affected area
   - Clear view of disease symptoms
3. Update model with more training data
4. Check image preprocessing in disease.py

## Location & GPS Issues

### Issue: "Location not available"
**Symptoms:**
- Disease detection works but location shows 0.0, 0.0
- "Failed to get location"
**Root Cause:**
- Location permission not granted
- GPS not enabled on device
- Emulator GPS not configured
**Solutions:**
1. Grant location permission:
   - Settings > Apps > Krishi App > Permissions > Location
2. Enable GPS:
   - On physical device: Settings > Location > Turn On
   - On emulator: Extended controls > Location > Set any location
3. Check permission request code in camera_preview_screen.dart
4. Use default coordinates as fallback (already implemented)

### Issue: "Latitude/Longitude format error"
**Symptoms:**
- API rejects location coordinates
- Shows "Invalid location"
**Root Cause:**
- Coordinates out of valid range
- Wrong format sent to API
**Solutions:**
1. Verify latitude range: -90 to 90
2. Verify longitude range: -180 to 180
3. Check coordinate format in disease detection request

## Firebase Authentication Issues

### Issue: "Firebase initialization failed"
**Symptoms:**
- App crashes on startup
- "FirebaseApp.initializeApp() failed"
**Root Cause:**
- google-services.json missing or invalid
- Firebase not properly configured
**Solutions:**
1. Ensure google-services.json exists:
   ```
   android/app/google-services.json
   ```
2. Download fresh google-services.json from Firebase Console:
   - Go to Firebase Console > Project Settings
   - Download google-services.json
   - Replace existing file
3. Rebuild app:
   ```bash
   flutter clean
   flutter pub get
   flutter run
   ```

### Issue: "Sign-in fails"
**Symptoms:**
- Login button doesn't work
- Returns "Authentication failed"
**Root Cause:**
- Firebase not configured in backend
- Invalid credentials
- Network issue
**Solutions:**
1. Check Firebase configuration in main.dart
2. Verify Firebase credentials in backend
3. Ensure internet connection available
4. Check email/password are correct
5. Try account signup if login fails

## Database Issues

### Issue: "Database connection failed"
**Symptoms:**
- Backend starts but database queries fail
- "java.sql.SQLException"
**Root Cause:**
- H2 database not initialized
- PostgreSQL connection (if using)
**Solutions:**
1. For H2 (default development):
   - Should auto-initialize
   - Check application.yml has H2 config
2. For PostgreSQL (production):
   - Ensure PostgreSQL server is running
   - Check connection string in application.yml
   - Verify credentials
3. Access H2 console:
   ```
   http://localhost:8081/h2-console
   ```

## Miscellaneous Issues

### Issue: "Port already in use"
**Symptoms:**
- "Address already in use: port 8081"
- "Port 8000 is already in use"
**Root Cause:**
- Service already running from previous session
- Another app using the port
**Solutions:**
1. Find process using port:
   ```bash
   netstat -ano | findstr :8081
   ```
2. Kill the process:
   ```bash
   taskkill /PID <PID> /F
   ```
3. Or use different ports:
   - Update application.yml for port 8081
   - Update app.py for port 8000

### Issue: "Maven build fails"
**Symptoms:**
- Build errors in backend
- "Maven compilation failed"
**Root Cause:**
- Missing dependencies
- Java version mismatch
- Corrupted Maven cache
**Solutions:**
1. Clean Maven cache:
   ```bash
   .\mvnw.cmd clean
   ```
2. Reinstall dependencies:
   ```bash
   .\mvnw.cmd install
   ```
3. Verify Java version:
   ```bash
   java -version
   ```
   Should be Java 17+
4. Update Maven:
   ```bash
   .\mvnw.cmd -v
   ```

### Issue: "Flutter app won't start"
**Symptoms:**
- "flutter run" shows errors
- App crashes immediately
**Root Cause:**
- Dependencies not installed
- Dart/Flutter version mismatch
- Configuration issues
**Solutions:**
1. Clean and reinstall:
   ```bash
   flutter clean
   flutter pub get
   flutter run
   ```
2. Check Flutter version:
   ```bash
   flutter doctor -v
   ```
3. Verify Dart version matches requirements in pubspec.yaml
4. Check for any deprecated dependencies

## Performance Issues

### Issue: "App is slow"
**Symptoms:**
- Lag when opening camera
- Slow API responses
- High memory usage
**Root Cause:**
- Large image files
- Unoptimized code
- Slow ML inference
**Solutions:**
1. Reduce image resolution:
   ```dart
   imageQuality: 70,  // Lower quality = faster
   ```
2. Clear app cache:
   - Settings > Apps > Krishi App > Storage > Clear Cache
3. Restart device/emulator
4. Monitor backend logs for slow queries
5. Check available RAM on device

## Debug Mode Tips

### Enable Verbose Logging
```bash
flutter run -v
```

### Check System Logs
```bash
adb logcat | grep krishi
```

### Inspect Network Traffic
```bash
# Backend logs
tail -f path/to/backend.log

# ML Service logs
# Check console output of python app.py
```

### Use Flutter DevTools
```bash
flutter pub global activate devtools
devtools
```

Then during app run:
```bash
flutter run
# Press 'd' to open DevTools
```

## Contact & Support

For issues not covered here:
1. Check backend logs and ML Service output
2. Run integration test: `python integration_test_suite.py`
3. Check [Configuration Checklist](CONFIGURATION_CHECKLIST.md)
4. Review code comments in respective source files
5. Check Krishi App backend repository for known issues

---

**Last Updated:** February 18, 2025
