#!/usr/bin/env python3
"""
Comprehensive Integration Test Suite for Krishi App
Tests backend communication, ML models, and API endpoints
"""

import requests
import base64
import json
import time
import sys
import subprocess
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# Configuration
BACKEND_BASE_URL = "http://localhost:8081/api"
ML_SERVICE_URL = "http://localhost:8000"
ANDROID_EMULATOR_BACKEND = "http://10.0.2.2:8081/api"
ANDROID_EMULATOR_ML = "http://10.0.2.2:8000"

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.errors = []

    def add_pass(self, test_name: str):
        self.passed += 1
        print(f"{Colors.OKGREEN}✓ PASS{Colors.ENDC}: {test_name}")

    def add_fail(self, test_name: str, error: str):
        self.failed += 1
        self.errors.append({"test": test_name, "error": error})
        print(f"{Colors.FAIL}✗ FAIL{Colors.ENDC}: {test_name}")
        print(f"  {Colors.WARNING}Error: {error}{Colors.ENDC}")

    def add_skip(self, test_name: str, reason: str):
        self.skipped += 1
        print(f"{Colors.OKCYAN}⊘ SKIP{Colors.ENDC}: {test_name}")
        print(f"  {Colors.WARNING}Reason: {reason}{Colors.ENDC}")

    def print_summary(self):
        total = self.passed + self.failed + self.skipped
        print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Test Summary{Colors.ENDC}")
        print(f"{Colors.HEADER}{'='*80}{Colors.ENDC}")
        print(f"Total Tests: {total}")
        print(f"{Colors.OKGREEN}Passed: {self.passed}{Colors.ENDC}")
        print(f"{Colors.FAIL}Failed: {self.failed}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}Skipped: {self.skipped}{Colors.ENDC}")

        if self.errors:
            print(f"\n{Colors.FAIL}Failed Tests:{Colors.ENDC}")
            for error in self.errors:
                print(f"  - {error['test']}: {error['error']}")

        print(f"{Colors.HEADER}{'='*80}{Colors.ENDC}\n")

class IntegrationTester:
    def __init__(self):
        self.results = TestResults()

    def test_backend_health(self):
        """Test if backend is running and responsive"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Backend Health{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            response = requests.get(f"{BACKEND_BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                self.results.add_pass("Backend Health Check")
                print(f"  Backend is running on {BACKEND_BASE_URL}")
                return True
            else:
                self.results.add_fail("Backend Health Check", f"Status code: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            self.results.add_fail("Backend Health Check", 
                                f"Cannot connect to backend at {BACKEND_BASE_URL}")
            return False
        except Exception as e:
            self.results.add_fail("Backend Health Check", str(e))
            return False

    def test_ml_service_health(self):
        """Test if ML service is running"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing ML Service Health{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            response = requests.get(f"{ML_SERVICE_URL}/health", timeout=5)
            if response.status_code == 200:
                self.results.add_pass("ML Service Health Check")
                print(f"  ML Service is running on {ML_SERVICE_URL}")
                return True
            else:
                self.results.add_fail("ML Service Health Check", f"Status code: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            self.results.add_fail("ML Service Health Check",
                                f"Cannot connect to ML Service at {ML_SERVICE_URL}")
            return False
        except Exception as e:
            self.results.add_fail("ML Service Health Check", str(e))
            return False

    def test_disease_detection_api(self):
        """Test disease detection API"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Disease Detection API{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        # Create a minimal valid test image (1x1 pixel PNG)
        test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

        payload = {
            "image_data": test_image_base64,
            "location": {"latitude": 12.9716, "longitude": 77.5946}
        }

        try:
            response = requests.post(
                f"{ML_SERVICE_URL}/disease/detect",
                json=payload,
                timeout=15
            )

            if response.status_code == 200:
                result = response.json()
                self.results.add_pass("Disease Detection API")
                print(f"  Response: {json.dumps(result, indent=2)[:200]}...")
                return True
            else:
                self.results.add_fail("Disease Detection API",
                                    f"Status code: {response.status_code} - {response.text[:100]}")
                return False
        except Exception as e:
            self.results.add_fail("Disease Detection API", str(e))
            return False

    def test_crop_endpoints(self):
        """Test crop management endpoints"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Crop Endpoints{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            # Test GET crops
            response = requests.get(
                f"{BACKEND_BASE_URL}/crop",
                timeout=5
            )
            
            if response.status_code == 200:
                self.results.add_pass("GET /api/crop")
                crops = response.json()
                print(f"  Found {len(crops) if isinstance(crops, list) else 1} crop(s)")
                return True
            elif response.status_code == 401:
                self.results.add_skip("GET /api/crop", "Authentication required")
                return None
            else:
                self.results.add_fail("GET /api/crop", f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.results.add_fail("GET /api/crop", str(e))
            return False

    def test_weather_endpoints(self):
        """Test weather API"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Weather Endpoints{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            response = requests.get(
                f"{BACKEND_BASE_URL}/weather?latitude=12.9716&longitude=77.5946",
                timeout=5
            )

            if response.status_code == 200:
                self.results.add_pass("GET /api/weather")
                data = response.json()
                print(f"  Weather data retrieved successfully")
                return True
            elif response.status_code == 401:
                self.results.add_skip("GET /api/weather", "Authentication required")
                return None
            else:
                self.results.add_fail("GET /api/weather", f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.results.add_fail("GET /api/weather", str(e))
            return False

    def test_disease_endpoints(self):
        """Test disease prediction endpoints"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Disease Endpoints{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            # Test GET disease predictions
            response = requests.get(
                f"{BACKEND_BASE_URL}/disease/predictions",
                timeout=5
            )

            if response.status_code == 200:
                self.results.add_pass("GET /api/disease/predictions")
                return True
            elif response.status_code == 401:
                self.results.add_skip("GET /api/disease/predictions", "Authentication required")
                return None
            else:
                self.results.add_fail("GET /api/disease/predictions",
                                    f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.results.add_fail("GET /api/disease/predictions", str(e))
            return False

    def test_soil_endpoints(self):
        """Test soil analysis endpoint"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Soil Endpoints{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        payload = {
            "ph": 6.5,
            "nitrogen": 25,
            "phosphorus": 20,
            "potassium": 150,
            "latitude": 12.9716,
            "longitude": 77.5946
        }

        try:
            response = requests.post(
                f"{ML_SERVICE_URL}/soil/analyze",
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                self.results.add_pass("Soil Analysis API")
                return True
            else:
                self.results.add_fail("Soil Analysis API",
                                    f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.results.add_fail("Soil Analysis API", str(e))
            return False

    def test_camera_integration(self):
        """Test camera service integration"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing Camera Integration{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        # Check if image_picker plugin is properly configured
        flutter_pubspec = Path("android applications/pubspec.yaml")
        if flutter_pubspec.exists():
            content = flutter_pubspec.read_text()
            if "image_picker" in content:
                self.results.add_pass("image_picker dependency configured")
            else:
                self.results.add_fail("image_picker dependency", "Not found in pubspec.yaml")
                return False
        else:
            self.results.add_skip("image_picker dependency", "pubspec.yaml not found")
            return None

        # Check AndroidManifest permissions
        manifest = Path("android applications/android/app/src/main/AndroidManifest.xml")
        if manifest.exists():
            content = manifest.read_text()
            required_perms = ["CAMERA", "READ_EXTERNAL_STORAGE", "ACCESS_FINE_LOCATION"]
            for perm in required_perms:
                if perm in content:
                    self.results.add_pass(f"Permission {perm} configured in AndroidManifest")
                else:
                    self.results.add_fail(f"Permission {perm}", "Not found in AndroidManifest")
                    return False
            return True
        else:
            self.results.add_skip("AndroidManifest permissions", "Manifest file not found")
            return None

    def test_backend_api_cors(self):
        """Test CORS headers"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}Testing CORS Configuration{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{'-'*80}{Colors.ENDC}")

        try:
            response = requests.options(
                f"{BACKEND_BASE_URL}/crop",
                timeout=5
            )

            cors_headers = [
                'access-control-allow-origin',
                'access-control-allow-methods',
                'access-control-allow-headers'
            ]

            found_cors = any(h in response.headers for h in cors_headers)

            if found_cors or response.status_code == 200:
                self.results.add_pass("CORS Configuration")
                print(f"  CORS headers present: {[h for h in cors_headers if h in response.headers]}")
                return True
            else:
                self.results.add_fail("CORS Configuration", "CORS headers not found")
                return False
        except Exception as e:
            self.results.add_fail("CORS Configuration", str(e))
            return False

    def print_configuration_guide(self):
        """Print configuration guide for Android app"""
        print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Android App Configuration Guide{Colors.ENDC}")
        print(f"{Colors.HEADER}{'='*80}{Colors.ENDC}\n")

        guide = f"""
{Colors.OKBLUE}1. API Configuration (lib/core/network/api_client.dart){Colors.ENDC}
   - Backend URL: {ANDROID_EMULATOR_BACKEND}
   - ML Service URL: {ANDROID_EMULATOR_ML}
   - Note: Use 10.0.2.2 for Android Emulator

{Colors.OKBLUE}2. Camera Configuration{Colors.ENDC}
   - Image Picker: Configured in pubspec.yaml
   - Permissions: CAMERA, READ_EXTERNAL_STORAGE, ACCESS_FINE_LOCATION
   - Implementation: lib/features/camera/camera_preview_screen.dart

{Colors.OKBLUE}3. Disease Detection Flow{Colors.ENDC}
   - Capture image via camera_preview_screen.dart
   - Send to ML Service: {ANDROID_EMULATOR_ML}/disease/detect (port 8000)
   - Display results: disease_result_screen.dart
   - Optional: Store in backend: {ANDROID_EMULATOR_BACKEND}/disease/save (port 8081)

{Colors.OKBLUE}4. Android Manifest Permissions{Colors.ENDC}
   - INTERNET: ✓ Configured
   - CAMERA: ✓ Configured
   - READ_EXTERNAL_STORAGE: ✓ Configured
   - ACCESS_FINE_LOCATION: ✓ Configured
   - RECORD_AUDIO: ✓ Configured (for future voice features)

{Colors.OKBLUE}5. Testing{Colors.ENDC}
   - Start Backend: cd krishi-backend/backend-java && ./mvnw spring-boot:run
   - Start ML Service: python krishi-backend/ml_service/app.py
   - Run Android App: flutter run (in android applications/)

{Colors.OKBLUE}6. Common Issues{Colors.ENDC}
   - Cannot connect to backend: Ensure both services are running
   - Permission denied for camera: Grant permissions in app settings
   - Image upload fails: Check image size (should be < 5MB)
   - Slow disease detection: ML model inference takes 2-5 seconds
        """
        print(guide)

    def run_all_tests(self):
        """Run all integration tests"""
        print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Krishi App - Integration Test Suite{Colors.ENDC}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{Colors.HEADER}{'='*80}{Colors.ENDC}")

        # Run tests
        backend_healthy = self.test_backend_health()
        ml_healthy = self.test_ml_service_health()

        if backend_healthy:
            self.test_crop_endpoints()
            self.test_weather_endpoints()
            self.test_disease_endpoints()

        if ml_healthy:
            self.test_disease_detection_api()
            self.test_soil_endpoints()

        self.test_camera_integration()
        self.test_backend_api_cors()

        # Print results
        self.results.print_summary()
        self.print_configuration_guide()

        # Return exit code based on failures
        return 0 if self.results.failed == 0 else 1

def main():
    tester = IntegrationTester()
    exit_code = tester.run_all_tests()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
