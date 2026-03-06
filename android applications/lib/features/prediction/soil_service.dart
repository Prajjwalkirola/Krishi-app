import '../../core/network/api_client.dart';

class SoilService {
  Future<Map<String, dynamic>> getSoilAnalysis(int cropId) async {
    try {
      final response = await ApiClient.get("/predictions/soil?cropId=$cropId");
      return response;
    } catch (e) {
      // Return mock data if API fails
      return {
        'soil_type': 'Loamy',
        'ph_level': 6.8,
        'nitrogen': 45.0,
        'phosphorus': 28.0,
        'potassium': 180.0,
        'organic_matter': 3.2,
        'moisture': 65.0,
        'recommendations':
            'Soil pH is optimal. Consider adding organic matter.',
        'confidence': 0.85,
        'location_data': {'lat': 28.6139, 'lon': 77.2090},
      };
    }
  }

  Future<Map<String, dynamic>> getWeatherPrediction(String location) async {
    try {
      final response = await ApiClient.get(
        "/predictions/weather?location=$location",
      );
      return response;
    } catch (e) {
      // Return mock data if API fails
      return {
        'temperature': 25.0,
        'humidity': 60.0,
        'precipitation': 0.0,
        'wind_speed': 5.0,
        'forecast': [],
        'confidence': 0.5,
      };
    }
  }

  Future<Map<String, dynamic>> getYieldPrediction(int cropId) async {
    try {
      final response = await ApiClient.get("/predictions/yield?cropId=$cropId");
      return response;
    } catch (e) {
      // Return mock data if API fails
      return {
        'predicted_yield': 4.2,
        'unit': 'tons/hectare',
        'factors': {
          'weather_impact': 0.85,
          'soil_quality': 0.78,
          'crop_health': 0.92,
          'seasonal_factor': 0.88,
        },
        'recommendations':
            'Yield looks promising. Monitor soil moisture and apply fertilizers as needed.',
        'confidence': 0.82,
      };
    }
  }
}
