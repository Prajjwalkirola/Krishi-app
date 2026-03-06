#!/usr/bin/env python3
"""
Mock IVR Simulator for Testing Krishi Calling System
This simulates Twilio calls without needing actual phone calls
"""

import requests
import json
from datetime import datetime
from uuid import uuid4

BASE_URL = "http://localhost:8081/api"


def _safe_console_text(value):
    text = str(value)
    try:
        text.encode("cp1252")
        return text
    except UnicodeEncodeError:
        return text.encode("ascii", "backslashreplace").decode("ascii")

class MockIVRSimulator:
    def __init__(self):
        self.call_sid = self._generate_call_sid()
        self.from_number = "+919876543210"
        self.to_number = "+911234567890"

    def _generate_call_sid(self):
        return f"CA{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid4().hex[:6].upper()}"
        
    def simulate_incoming_call(self):
        """Simulate an incoming call"""
        # Use a new CallSid for every simulated incoming call to avoid DB uniqueness conflicts.
        self.call_sid = self._generate_call_sid()
        print("\n" + "="*60)
        print("SIMULATING INCOMING CALL")
        print("="*60)
        print(f"Call SID: {self.call_sid}")
        print(f"From: {self.from_number}")
        print(f"To: {self.to_number}")
        
        response = requests.post(
            f"{BASE_URL}/ivr/incoming-call",
            data={
                "CallSid": self.call_sid,
                "From": self.from_number,
                "To": self.to_number
            }
        )
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response:\n{_safe_console_text(response.text)}")
        
        return response
    
    def select_language(self, choice):
        """Simulate language selection"""
        print(f"\nSelecting Language: {'Hindi' if choice == '1' else 'English'}")
        
        response = requests.post(
            f"{BASE_URL}/ivr/language",
            data={
                "CallSid": self.call_sid,
                "Digits": choice
            }
        )
        
        print(f"Response:\n{_safe_console_text(response.text)}")
        return response
    
    def select_menu(self, choice):
        """Simulate menu selection"""
        menu_options = {
            "1": "Weather Information",
            "2": "Crop Advice",
            "3": "Disease Help",
            "4": "AI Voice Advisor",
            "9": "Repeat Menu"
        }
        
        print(f"\nSelecting Menu: {menu_options.get(choice, 'Unknown')}")
        
        response = requests.post(
            f"{BASE_URL}/ivr/menu",
            data={
                "CallSid": self.call_sid,
                "Digits": choice
            }
        )
        
        print(f"Response:\n{_safe_console_text(response.text)}")
        return response
    
    def provide_speech_input(self, endpoint, speech_text):
        """Simulate speech input"""
        print(f"\nSpeaking: {speech_text}")
        
        response = requests.post(
            f"{BASE_URL}/ivr/{endpoint}",
            data={
                "CallSid": self.call_sid,
                "SpeechResult": speech_text
            }
        )
        
        print(f"Response:\n{_safe_console_text(response.text)}")
        return response
    
    def test_weather_flow(self):
        """Test complete weather information flow"""
        print("\n" + "="*60)
        print("TESTING WEATHER FLOW")
        print("="*60)
        
        self.simulate_incoming_call()
        self.select_language("1")  # Hindi
        self.select_menu("1")  # Weather
        self.provide_speech_input("weather-response", "Delhi")
    
    def test_ai_advisor_flow(self):
        """Test AI advisor flow"""
        print("\n" + "="*60)
        print("TESTING AI ADVISOR FLOW")
        print("="*60)
        
        self.simulate_incoming_call()
        self.select_language("1")  # Hindi
        self.select_menu("4")  # AI Advisor
        self.provide_speech_input("ai-response", "Which crop is best for this season?")
    
    def test_outbound_alert(self, farmer_id=None):
        """Test outbound alert call"""
        print("\n" + "="*60)
        print("TESTING OUTBOUND ALERT")
        print("="*60)
        
        if farmer_id is None:
            farmer_id = self.get_or_create_farmer_id()

        alert_data = {
            "farmerId": farmer_id,
            "alertType": "WEATHER",
            "priority": "HIGH",
            "message": "Heavy rain expected tomorrow. Protect your crops."
        }
        
        response = requests.post(
            f"{BASE_URL}/calls/alert",
            json=alert_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=True)}")
        
        return response

    def get_or_create_farmer_id(self):
        """Get existing farmer id or create a test farmer."""
        response = requests.get(f"{BASE_URL}/farmers")
        if response.status_code == 200:
            farmers = response.json()
            if farmers:
                farmer_id = farmers[0].get("id")
                if farmer_id is not None:
                    print(f"\nUsing existing farmer ID: {farmer_id}")
                    return farmer_id

        phone = f"9{datetime.now().strftime('%H%M%S%f')[:9]}"
        payload = {
            "name": "IVR Test Farmer",
            "phone": phone,
            "village": "Test Village",
            "district": "Delhi",
            "state": "Delhi",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "language": "hi"
        }
        create_response = requests.post(
            f"{BASE_URL}/farmers",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        if create_response.status_code not in {200, 201}:
            raise RuntimeError(
                f"Failed to create test farmer: {create_response.status_code} {create_response.text}"
            )

        created = create_response.json()
        farmer_id = created.get("id")
        if farmer_id is None:
            raise RuntimeError("Created farmer response missing id")

        print(f"\nCreated test farmer ID: {farmer_id}")
        return farmer_id
    
    def test_weather_alert(self, location="Delhi"):
        """Test weather alert to multiple farmers"""
        print("\n" + "="*60)
        print(f"TESTING WEATHER ALERT FOR {location}")
        print("="*60)
        
        response = requests.post(
            f"{BASE_URL}/calls/weather-alert",
            params={
                "location": location,
                "message": "Heavy rain expected in next 24 hours"
            }
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=True)}")
        
        return response
    
    def get_call_history(self, farmer_id=1):
        """Get call history for a farmer"""
        print("\n" + "="*60)
        print(f"GETTING CALL HISTORY FOR FARMER {farmer_id}")
        print("="*60)
        
        response = requests.get(f"{BASE_URL}/calls/history/{farmer_id}")
        
        print(f"Response Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=True)}")
        else:
            print(f"Response:\n{_safe_console_text(response.text)}")
        
        return response
    
    def get_analytics(self):
        """Get call analytics"""
        print("\n" + "="*60)
        print("GETTING CALL ANALYTICS")
        print("="*60)
        
        response = requests.get(f"{BASE_URL}/calls/analytics")
        
        print(f"Response Status: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=True)}")
        
        return response

def main():
    """Main test runner"""
    simulator = MockIVRSimulator()
    
    print("\n" + "="*60)
    print("KRISHI IVR MOCK SIMULATOR")
    print("="*60)
    print("\nSelect test to run:")
    print("1. Test Weather Flow")
    print("2. Test AI Advisor Flow")
    print("3. Test Outbound Alert")
    print("4. Test Weather Alert")
    print("5. Get Call History")
    print("6. Get Analytics")
    print("7. Run All Tests")
    print("0. Exit")
    
    choice = input("\nEnter choice: ")
    
    if choice == "1":
        simulator.test_weather_flow()
    elif choice == "2":
        simulator.test_ai_advisor_flow()
    elif choice == "3":
        simulator.test_outbound_alert()
    elif choice == "4":
        simulator.test_weather_alert()
    elif choice == "5":
        simulator.get_call_history()
    elif choice == "6":
        simulator.get_analytics()
    elif choice == "7":
        print("\nRunning all tests...\n")
        simulator.test_weather_flow()
        simulator.test_ai_advisor_flow()
        simulator.test_outbound_alert()
        simulator.get_call_history()
        simulator.get_analytics()
    elif choice == "0":
        print("\nGoodbye!")
        return
    else:
        print("\nInvalid choice!")
    
    print("\nTest completed!")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\nError: Cannot connect to backend at " + BASE_URL)
        print("Make sure the backend is running on port 8081")
    except Exception as e:
        print(f"\nError: {str(e)}")
