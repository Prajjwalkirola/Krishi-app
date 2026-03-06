import requests
import json
import base64
import sys

BASE_URL = "http://localhost:8000"

def test_health():
    """Test ML service health"""
    print("\n[1] Testing ML Service Health...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Status: {data['status']}")
            print(f"✓ Models: {data.get('neural_engine', {}).get('loaded_models', [])}")
            print(f"✓ Pipelines: {data.get('pipelines', {})}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_smart_query():
    """Test smart query pipeline"""
    print("\n[2] Testing Smart Query Pipeline...")
    try:
        payload = {
            "query": "What is the weather forecast for wheat crop?",
            "context": {"crop": "wheat", "location": "Punjab"}
        }
        response = requests.post(f"{BASE_URL}/smart-query/process", json=payload, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Intent: {data.get('intent', 'N/A')}")
            print(f"✓ Confidence: {data.get('confidence', 0):.2f}")
            print(f"✓ Entities: {data.get('entities', {})}")
            return True
        else:
            print(f"✗ Query failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_disease_detection():
    """Test disease detection pipeline"""
    print("\n[3] Testing Disease Detection Pipeline...")
    try:
        # Create a small test image (1x1 red pixel)
        import numpy as np
        from PIL import Image
        import io
        
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[:, :] = [0, 255, 0]  # Green image
        pil_img = Image.fromarray(img)
        
        buffer = io.BytesIO()
        pil_img.save(buffer, format='PNG')
        img_bytes = buffer.getvalue()
        img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        
        payload = {
            "image_data": f"data:image/png;base64,{img_base64}",
            "location": {"latitude": 30.7333, "longitude": 76.7794}
        }
        
        response = requests.post(f"{BASE_URL}/disease/detect", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Disease Detected: {data.get('disease_detected', False)}")
            print(f"✓ Confidence: {data.get('confidence', 0):.2f}")
            print(f"✓ Disease: {data.get('disease_name', 'N/A')}")
            return True
        else:
            print(f"✗ Detection failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_soil_analysis():
    """Test soil analysis pipeline"""
    print("\n[4] Testing Soil Analysis Pipeline...")
    try:
        payload = {
            "N": 40,
            "P": 30,
            "K": 20,
            "pH": 6.5,
            "temperature": 25,
            "humidity": 60,
            "rainfall": 100
        }
        response = requests.post(f"{BASE_URL}/soil/analyze", json=payload, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Soil Health Score: {data.get('soil_health_score', 0):.2f}")
            print(f"✓ Fertility Class: {data.get('fertility_class', 'N/A')}")
            print(f"✓ Recommendations: {len(data.get('recommendations', []))} items")
            return True
        else:
            print(f"✗ Analysis failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_yield_prediction():
    """Test yield prediction pipeline"""
    print("\n[5] Testing Yield Prediction Pipeline...")
    try:
        payload = {
            "crop_type": "wheat",
            "temperature": 25,
            "humidity": 60,
            "rainfall": 100,
            "soil_N": 40,
            "soil_P": 30,
            "soil_K": 20,
            "soil_pH": 6.5
        }
        response = requests.post(f"{BASE_URL}/yield/predict", json=payload, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Predicted Yield: {data.get('predicted_yield', 0):.2f} {data.get('yield_unit', '')}")
            print(f"✓ Confidence: {data.get('confidence', 0):.2f}")
            return True
        else:
            print(f"✗ Prediction failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("=" * 60)
    print("KRISHI ML PIPELINE TEST SUITE")
    print("=" * 60)
    
    results = []
    
    # Run all tests
    results.append(("Health Check", test_health()))
    results.append(("Smart Query", test_smart_query()))
    results.append(("Disease Detection", test_disease_detection()))
    results.append(("Soil Analysis", test_soil_analysis()))
    results.append(("Yield Prediction", test_yield_prediction()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ ALL PIPELINE TESTS PASSED!")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
