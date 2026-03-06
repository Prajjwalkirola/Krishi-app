import requests
import json

BASE_URL = "http://localhost:8000"

def test_weather_prediction():
    url = f"{BASE_URL}/weather/predict"
    params = {"location": "Delhi"}
    response = requests.get(url, params=params)
    print(f"Weather Prediction Status: {response.status_code}")
    if response.status_code == 200:
        print("Response:", response.json())
    else:
        print("Error:", response.text)

def test_soil_prediction():
    url = f"{BASE_URL}/soil/predict"
    params = {"crop_id": 1}
    response = requests.get(url, params=params)
    print(f"Soil Prediction Status: {response.status_code}")
    if response.status_code == 200:
        print("Response:", response.json())
    else:
        print("Error:", response.text)

def test_yield_prediction():
    url = f"{BASE_URL}/yield/predict"
    params = {"crop_id": 1}
    response = requests.get(url, params=params)
    print(f"Yield Prediction Status: {response.status_code}")
    if response.status_code == 200:
        print("Response:", response.json())
    else:
        print("Error:", response.text)

def test_disease_detection():
    url = f"{BASE_URL}/disease/detect"
    # For test, send without file to see error
    response = requests.post(url)
    print(f"Disease Detection Status: {response.status_code}")
    if response.status_code == 200:
        print("Response:", response.json())
    else:
        print("Error:", response.text)

if __name__ == "__main__":
    print("Testing ML Service Endpoints...")
    test_weather_prediction()
    test_soil_prediction()
    test_yield_prediction()
    test_disease_detection()
