import os
import requests
from typing import Dict, List, Optional
from datetime import datetime
from core.logger import setup_logger
from services.openrouter_service import chat as openrouter_chat

logger = setup_logger()

class GenAIAdvisor:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "")
        self.base_url = "https://api.openai.com/v1/chat/completions"
        self.model = os.getenv("AI_MODEL", "gpt-3.5-turbo")
        self.max_tokens = int(os.getenv("AI_MAX_TOKENS", "500"))
        self.temperature = float(os.getenv("AI_TEMPERATURE", "0.7"))

        # Enterprise features
        self.enable_caching = os.getenv("AI_ENABLE_CACHING", "true").lower() == "true"
        self.cache = {}  # Simple in-memory cache for development

    def get_advice(self, context: Dict) -> str:
        """
        Generate AI-powered agricultural advice based on context with enhanced knowledge
        """
        try:
            if self.openrouter_api_key:
                prompt = self._build_enhanced_prompt(context)
                response = openrouter_chat(prompt, context)
                if response and isinstance(response, str):
                    return response

            if not self.api_key:
                logger.warning("OpenAI API key not found, returning enhanced mock advice")
                return self._get_enhanced_mock_advice(context)

            # Enhanced prompt with agricultural knowledge
            prompt = self._build_enhanced_prompt(context)

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 400,
                "temperature": 0.7
            }

            response = requests.post(self.base_url, headers=headers, json=data, timeout=10)
            response.raise_for_status()

            result = response.json()
            advice = result["choices"][0]["message"]["content"].strip()

            logger.info("Generated enhanced AI advice successfully")
            return advice

        except Exception as e:
            logger.error(f"Error generating AI advice: {str(e)}")
            return self._get_enhanced_mock_advice(context)

    def _build_prompt(self, context: Dict) -> str:
        """Build prompt for AI model"""
        disease = context.get("disease", "unknown")
        severity = context.get("severity", "medium")
        location = context.get("location", "general area")

        prompt = f"""
        As an agricultural expert, provide specific advice for a crop disease issue:

        Disease: {disease}
        Severity: {severity}
        Location: {location}

        Please provide:
        1. Immediate treatment recommendations
        2. Long-term preventive measures
        3. Expected outcomes

        Keep the response concise but informative.
        """

        return prompt.strip()

    def get_welcome_message(self, user_info: Dict) -> str:
        """
        Generate a personalized welcome message for the user
        """
        try:
            if self.openrouter_api_key:
                prompt = self._build_welcome_prompt(user_info)
                response = openrouter_chat(prompt, {"page": "welcome", "user": user_info})
                if response and isinstance(response, str):
                    return response

            if not self.api_key:
                logger.warning("OpenAI API key not found, returning mock welcome")
                return self._get_mock_welcome(user_info)

            prompt = self._build_welcome_prompt(user_info)

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 150,
                "temperature": 0.8
            }

            response = requests.post(self.base_url, headers=headers, json=data, timeout=10)
            response.raise_for_status()

            result = response.json()
            welcome = result["choices"][0]["message"]["content"].strip()

            logger.info("Generated welcome message successfully")
            return welcome

        except Exception as e:
            logger.error(f"Error generating welcome message: {str(e)}")
            return self._get_mock_welcome(user_info)

    def get_smart_reply(self, user_message: str, context: Dict = None) -> str:
        """
        Generate a smart reply to user messages
        """
        try:
            if self.openrouter_api_key:
                response = openrouter_chat(user_message, context or {})
                if response and isinstance(response, str):
                    return response

            if not self.api_key:
                logger.warning("OpenAI API key not found, returning mock reply")
                return self._get_mock_reply(user_message)

            prompt = self._build_reply_prompt(user_message, context or {})

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 200,
                "temperature": 0.7
            }

            response = requests.post(self.base_url, headers=headers, json=data, timeout=10)
            response.raise_for_status()

            result = response.json()
            reply = result["choices"][0]["message"]["content"].strip()

            logger.info("Generated smart reply successfully")
            return reply

        except Exception as e:
            logger.error(f"Error generating smart reply: {str(e)}")
            return self._get_mock_reply(user_message)

    def _build_welcome_prompt(self, user_info: Dict) -> str:
        """Build prompt for welcome message"""
        name = user_info.get("name", "farmer")
        time_of_day = user_info.get("time_of_day", "day")

        prompt = f"""
        As a friendly agricultural assistant, create a warm welcome message for a user who just signed in or signed up.

        User name: {name}
        Time of day: {time_of_day}

        Make it personalized, encouraging, and related to farming/agriculture. Keep it concise (under 100 words).
        """

        return prompt.strip()

    def _build_reply_prompt(self, user_message: str, context: Dict) -> str:
        """Build prompt for smart reply"""
        context_str = f"Context: {context}" if context else ""

        prompt = f"""
        As an AI agricultural assistant, provide a helpful and smart reply to the user's message.

        User message: {user_message}
        {context_str}

        Keep the reply informative, friendly, and relevant to agriculture. If the message is not agriculture-related, gently steer it towards farming topics.
        """

        return prompt.strip()

    def _get_mock_welcome(self, user_info: Dict) -> str:
        """Fallback mock welcome message"""
        name = user_info.get("name", "farmer")
        return f"Welcome back, {name}! Ready to optimize your farm today?"

    def _get_mock_reply(self, user_message: str) -> str:
        """Fallback mock smart reply"""
        return "That's an interesting point! As your farming assistant, I'm here to help with crop management, weather insights, and more. What specific agricultural topic can I assist you with?"

    def _get_enhanced_mock_advice(self, context: Dict) -> str:
        """Enhanced fallback mock advice with agricultural knowledge"""
        disease = context.get("disease", "unknown").lower()
        crop_type = context.get("crop_type", "general crop")
        severity = context.get("severity", "medium")

        # Enhanced knowledge-based responses
        enhanced_advices = {
            "leaf_blight": f"""
            IMMEDIATE ACTIONS (Next 24-48 hours):
            - Isolate affected {crop_type} plants to prevent spread
            - Remove and destroy severely infected leaves
            - Avoid overhead watering to reduce humidity

            TREATMENT OPTIONS:
            - Apply copper-based fungicide (2-4 oz per gallon) every 7-10 days
            - Use neem oil spray (1-2 tbsp per gallon) as organic alternative
            - Apply baking soda solution (1 tsp per quart) for mild cases

            PREVENTION STRATEGIES:
            - Improve air circulation through proper plant spacing
            - Water at soil level, not on leaves
            - Apply mulch to reduce soil splash
            - Rotate crops annually to break disease cycle

            MONITORING PLAN:
            - Check plants daily for new lesions
            - Keep treatment log with dates and observations
            - Monitor weather for extended wet periods

            EXPECTED OUTCOMES:
            - Visible improvement in 3-5 days with proper treatment
            - Full recovery in 1-2 weeks for mild infections
            - Severe cases may require multiple treatments
            """,

            "powdery_mildew": f"""
            IMMEDIATE ACTIONS:
            - Increase ventilation around {crop_type} plants
            - Remove heavily infected leaves (dispose in trash, not compost)
            - Avoid fertilizing until disease is controlled

            TREATMENT OPTIONS:
            - Sulfur-based fungicide (follow label instructions)
            - Potassium bicarbonate spray (1-2 tbsp per gallon)
            - Milk spray (1:9 ratio with water) for organic control
            - Systemic fungicides for severe infections

            PREVENTION STRATEGIES:
            - Plant resistant varieties when available
            - Space plants adequately for air circulation
            - Avoid overhead irrigation
            - Apply compost tea to strengthen plant immunity

            ENVIRONMENTAL CONSIDERATIONS:
            - Thrives in 60-80°F temperatures with high humidity
            - Reduce humidity through better air circulation
            - Morning sun helps dry dew quickly

            EXPECTED OUTCOMES:
            - Symptoms reduce within 3-7 days of treatment
            - Complete control in 10-14 days
            - Prevention is key for recurring issues
            """,

            "root_rot": f"""
            IMMEDIATE ACTIONS:
            - Stop watering {crop_type} immediately
            - Improve drainage by aerating soil
            - Remove affected plants if severely infected

            TREATMENT OPTIONS:
            - Apply fungicide drench (thiophanate-methyl based)
            - Use hydrogen peroxide solution (1 oz per gallon) for mild cases
            - Apply beneficial fungi (Trichoderma) to soil
            - Systemic fungicides for established infections

            PREVENTION STRATEGIES:
            - Ensure proper soil drainage
            - Avoid overwatering - let soil dry between waterings
            - Use raised beds in poorly draining areas
            - Sterilize tools and pots between uses

            MONITORING PLAN:
            - Check soil moisture with finger test (dry 1-2 inches deep)
            - Monitor for wilting, yellowing, stunted growth
            - Test soil pH and nutrient levels

            EXPECTED OUTCOMES:
            - Recovery may take 2-4 weeks depending on severity
            - New growth indicates successful treatment
            - Prevention prevents recurrence
            """,

            "nutrient_deficiency": f"""
            IMMEDIATE ACTIONS:
            - Test soil pH and nutrient levels
            - Apply appropriate fertilizer based on deficiency symptoms
            - Adjust watering practices

            TREATMENT OPTIONS:
            - Nitrogen deficiency: Apply urea or ammonium nitrate (1-2 lbs/100 sq ft)
            - Phosphorus deficiency: Use bone meal or superphosphate
            - Potassium deficiency: Apply potassium sulfate or wood ash
            - Iron deficiency: Use chelated iron foliar spray

            PREVENTION STRATEGIES:
            - Regular soil testing (every 2-3 years)
            - Use balanced fertilizers appropriate for {crop_type}
            - Maintain proper soil pH (6.0-7.0 for most crops)
            - Practice crop rotation to maintain soil fertility

            MONITORING PLAN:
            - Observe leaf color and growth patterns
            - Keep fertilizer application records
            - Monitor soil moisture and pH regularly

            EXPECTED OUTCOMES:
            - Visible improvement in 1-2 weeks with foliar applications
            - Soil treatments show results in 3-6 weeks
            - Healthy green color indicates correction
            """
        }

        return enhanced_advices.get(disease.replace(" ", "_"),
                                  f"""
        GENERAL AGRICULTURAL ADVICE FOR {crop_type.upper()}:

        IMMEDIATE ASSESSMENT:
        - Document symptoms with photos and notes
        - Check recent weather patterns and watering schedule
        - Test soil pH and nutrient levels if possible

        TREATMENT APPROACH:
        - Start with least toxic methods (cultural, biological)
        - Use chemical treatments only when necessary
        - Follow label instructions precisely
        - Wear protective gear during applications

        PREVENTION FOCUS:
        - Maintain plant health through proper nutrition
        - Monitor regularly for early detection
        - Practice integrated pest management
        - Keep detailed records for future reference

        PROFESSIONAL CONSULTATION:
        - Contact local agricultural extension service
        - Consult certified crop advisors
        - Consider soil and tissue testing
        - Join local farming communities for peer advice

        Remember: Early intervention is key to successful treatment. When in doubt, consult agricultural professionals in your area.
        """).strip()

    def get_context_aware_insights(self, user_id: str, page_context: str, user_data: Dict) -> Dict:
        """
        Generate context-aware insights for any page in the application
        """
        try:
            cache_key = f"{user_id}_{page_context}_{hash(str(user_data))}"
            if self.enable_caching and cache_key in self.cache:
                return self.cache[cache_key]

            insights = self._generate_page_insights(user_id, page_context, user_data)

            if self.enable_caching:
                self.cache[cache_key] = insights

            return insights

        except Exception as e:
            logger.error(f"Error generating context-aware insights: {str(e)}")
            return self._get_fallback_insights(page_context)

    def _generate_page_insights(self, user_id: str, page_context: str, user_data: Dict) -> Dict:
        """Generate insights based on page context"""
        context_handlers = {
            "dashboard": self._get_dashboard_insights,
            "crop_management": self._get_crop_insights,
            "weather": self._get_weather_insights,
            "soil_analysis": self._get_soil_insights,
            "disease_detection": self._get_disease_insights,
            "yield_prediction": self._get_yield_insights,
            "task_management": self._get_task_insights,
        }

        handler = context_handlers.get(page_context, self._get_general_insights)
        return handler(user_data)

    def _get_dashboard_insights(self, user_data: Dict) -> Dict:
        """Generate personalized dashboard insights"""
        crops = user_data.get("crops", [])
        weather = user_data.get("weather", {})
        tasks = user_data.get("tasks", [])

        prompt = f"""
        As an AI agricultural consultant, analyze this farmer's current situation and provide personalized insights:

        Farmer Profile:
        - Location: {user_data.get('location', 'Unknown')}
        - Active Crops: {len(crops)}
        - Pending Tasks: {len(tasks)}
        - Current Weather: {weather.get('condition', 'Unknown')}

        Provide:
        1. 2-3 priority actions for today
        2. Key insights about their farm status
        3. Proactive recommendations
        4. Risk alerts if any

        Keep responses actionable and specific.
        """

        if self.api_key:
            response = self._call_ai_api(prompt, max_tokens=300)
        else:
            response = self._get_mock_dashboard_insights(user_data)

        return {
            "page": "dashboard",
            "insights": self._parse_insights_response(response),
            "timestamp": datetime.now().isoformat(),
            "personalized": True
        }

    def _get_crop_insights(self, user_data: Dict) -> Dict:
        """Generate crop-specific insights"""
        crop_data = user_data.get("current_crop", {})

        prompt = f"""
        Analyze this specific crop and provide expert recommendations:

        Crop Details:
        - Type: {crop_data.get('name', 'Unknown')}
        - Age: {crop_data.get('age_days', 0)} days
        - Health Status: {crop_data.get('health', 'Unknown')}
        - Location: {user_data.get('location', 'Unknown')}

        Provide:
        1. Current health assessment
        2. Immediate care recommendations
        3. Growth stage insights
        4. Potential issues to watch for
        """

        if self.api_key:
            response = self._call_ai_api(prompt, max_tokens=250)
        else:
            response = self._get_mock_crop_insights(crop_data)

        return {
            "page": "crop_management",
            "insights": self._parse_insights_response(response),
            "crop_id": crop_data.get('id'),
            "timestamp": datetime.now().isoformat()
        }

    def _get_weather_insights(self, user_data: Dict) -> Dict:
        """Generate weather-based agricultural insights"""
        weather_data = user_data.get("weather_data", {})

        prompt = f"""
        Analyze weather conditions and provide farming recommendations:

        Current Weather:
        - Temperature: {weather_data.get('temperature', 'Unknown')}°C
        - Humidity: {weather_data.get('humidity', 'Unknown')}%
        - Rainfall: {weather_data.get('rainfall', 0)}mm
        - Wind: {weather_data.get('wind_speed', 0)}km/h

        Forecast: {weather_data.get('forecast', 'Unknown')}

        Active Crops: {user_data.get('crop_types', [])}

        Provide:
        1. Weather impact on crops
        2. Recommended actions
        3. Risk assessments
        4. Timing suggestions for farm activities
        """

        if self.api_key:
            response = self._call_ai_api(prompt, max_tokens=300)
        else:
            response = self._get_mock_weather_insights(weather_data)

        return {
            "page": "weather",
            "insights": self._parse_insights_response(response),
            "weather_impact": self._assess_weather_impact(weather_data),
            "timestamp": datetime.now().isoformat()
        }

    def _call_ai_api(self, prompt: str, max_tokens: int = 300) -> str:
        """Unified method to call AI API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": self.temperature
            }

            response = requests.post(self.base_url, headers=headers, json=data, timeout=15)
            response.raise_for_status()

            result = response.json()
            return result["choices"][0]["message"]["content"].strip()

        except Exception as e:
            logger.error(f"AI API call failed: {str(e)}")
            return ""

    def _parse_insights_response(self, response: str) -> List[Dict]:
        """Parse AI response into structured insights"""
        if not response:
            return [{"type": "info", "message": "AI insights temporarily unavailable"}]

        # Split response into sections and create structured insights
        lines = response.split('\n')
        insights = []
        current_section = ""

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line[0].isdigit() and line[1] in ['.', ')']:
                # New section
                current_section = line[2:].strip()
                insights.append({
                    "type": "recommendation",
                    "title": current_section,
                    "message": "",
                    "priority": "medium"
                })
            elif insights and line.startswith('-'):
                # Detail under current insight
                if insights[-1]["message"]:
                    insights[-1]["message"] += " " + line[1:].strip()
                else:
                    insights[-1]["message"] = line[1:].strip()
            elif insights:
                # Continuation of current insight
                if insights[-1]["message"]:
                    insights[-1]["message"] += " " + line
                else:
                    insights[-1]["message"] = line

        return insights if insights else [{"type": "info", "message": response}]

    def _assess_weather_impact(self, weather_data: Dict) -> str:
        """Assess weather impact on farming activities"""
        temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        rainfall = weather_data.get('rainfall', 0)

        if rainfall > 50:
            return "high_rainfall"
        elif temp > 35:
            return "heat_stress"
        elif temp < 10:
            return "cold_stress"
        elif humidity > 80:
            return "high_humidity_risk"
        else:
            return "favorable"

    # Mock methods for fallback
    def _get_mock_dashboard_insights(self, user_data: Dict) -> List[Dict]:
        return [
            {
                "type": "priority",
                "title": "Check soil moisture",
                "message": "Recent weather patterns suggest checking soil moisture levels for your crops",
                "priority": "high"
            },
            {
                "type": "insight",
                "title": "Optimal planting window",
                "message": "Based on your location's climate, next week is optimal for planting season crops",
                "priority": "medium"
            }
        ]

    def _get_mock_crop_insights(self, crop_data: Dict) -> List[Dict]:
        return [
            {
                "type": "health",
                "title": "Crop health status",
                "message": f"Your {crop_data.get('name', 'crop')} appears healthy. Continue monitoring for pests.",
                "priority": "low"
            }
        ]

    def _get_mock_weather_insights(self, weather_data: Dict) -> List[Dict]:
        return [
            {
                "type": "weather",
                "title": "Weather advisory",
                "message": "Current conditions are favorable for field activities. Plan irrigation accordingly.",
                "priority": "medium"
            }
        ]

    def _get_fallback_insights(self, page_context: str) -> Dict:
        """Fallback insights when AI is unavailable"""
        return {
            "page": page_context,
            "insights": [{
                "type": "info",
                "title": "AI Insights Unavailable",
                "message": "Smart insights are temporarily offline. Basic recommendations are still available.",
                "priority": "low"
            }],
            "timestamp": datetime.now().isoformat(),
            "fallback": True
        }

    # Additional context handlers
    def _get_soil_insights(self, user_data: Dict) -> Dict:
        return {"page": "soil_analysis", "insights": []}

    def _get_disease_insights(self, user_data: Dict) -> Dict:
        return {"page": "disease_detection", "insights": []}

    def _get_yield_insights(self, user_data: Dict) -> Dict:
        return {"page": "yield_prediction", "insights": []}

    def _get_task_insights(self, user_data: Dict) -> Dict:
        return {"page": "task_management", "insights": []}

    def _get_general_insights(self, user_data: Dict) -> Dict:
        return {"page": "general", "insights": []}
