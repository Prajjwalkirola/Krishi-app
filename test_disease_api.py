import requests
import base64
import json

# Test the disease detection API
def test_disease_api():
    # Create a simple test image (1x1 pixel PNG in base64)
    # This is a minimal valid PNG image encoded in base64
    test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

    # API endpoint
    url = "http://localhost:8000/disease/detect"

    # Request payload
    payload = {
        "image_data": test_image_base64,
        "location": {"latitude": 12.9716, "longitude": 77.5946}
    }

    try:
        print("Testing disease detection API...")
        response = requests.post(url, json=payload)

        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("API Response:")
            print(json.dumps(result, indent=2))
            print("\n✅ API is working correctly!")
        else:
            print(f"❌ API Error: {response.text}")

    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the backend server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_disease_api()
