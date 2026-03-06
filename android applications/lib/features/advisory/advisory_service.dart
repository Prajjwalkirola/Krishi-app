import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:krishi_app/core/constants/api_endpoints.dart';

class AdvisoryService {
  AdvisoryService._(); // private constructor

  /// 🌦 Weather based advisory
  static Future<String> getWeatherAdvisory({
    required String location,
    required double temperature,
    required int humidity,
    required String condition,
  }) async {
    try {
      final response = await http.post(
        Uri.parse(ApiEndpoints.weatherAdvisory),
        headers: _headers,
        body: jsonEncode({
          "location": location,
          "temperature": temperature,
          "humidity": humidity,
          "condition": condition,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return data['advisory'] ?? _defaultWeatherTip(condition);
      }
    } catch (_) {}

    return _defaultWeatherTip(condition);
  }

  /// 🌱 Soil advisory
  static Future<String> getSoilAdvisory({
    required String soilType,
    required double ph,
    required String crop,
  }) async {
    try {
      final response = await http.post(
        Uri.parse(ApiEndpoints.soilAdvisory),
        headers: _headers,
        body: jsonEncode({
          "soil_type": soilType,
          "ph": ph,
          "crop": crop,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return data['advisory'] ?? _defaultSoilTip(soilType);
      }
    } catch (_) {}

    return _defaultSoilTip(soilType);
  }

  /// 🌾 Crop health advisory (camera / ML)
  static Future<String> getCropHealthAdvisory({
    required String disease,
    required double confidence,
  }) async {
    if (confidence < 0.6) {
      return "Image not clear. Please retake the photo with good lighting.";
    }

    try {
      final response = await http.post(
        Uri.parse(ApiEndpoints.cropHealthAdvisory),
        headers: _headers,
        body: jsonEncode({
          "disease": disease,
          "confidence": confidence,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return data['advisory'] ??
            "Detected $disease. Apply recommended treatment immediately.";
      }
    } catch (_) {}

    return "Detected $disease. Consult local agricultural expert.";
  }

  /// 📈 Yield improvement advisory
  static Future<String> getYieldAdvisory({
    required String crop,
    required String region,
    required String season,
  }) async {
    try {
      final response = await http.post(
        Uri.parse(ApiEndpoints.yieldAdvisory),
        headers: _headers,
        body: jsonEncode({
          "crop": crop,
          "region": region,
          "season": season,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return data['advisory'] ??
            "Maintain proper irrigation and nutrient balance.";
      }
    } catch (_) {}

    return "Ensure timely irrigation and balanced fertilizer usage.";
  }

  // 🔐 Headers
  static const Map<String, String> _headers = {
    "Content-Type": "application/json",
  };

  // 🔁 FALLBACK ADVISORIES (Offline support)

  static String _defaultWeatherTip(String condition) {
    switch (condition.toLowerCase()) {
      case 'rain':
        return "Rain expected. Avoid irrigation and monitor drainage.";
      case 'heat':
        return "High temperature detected. Increase irrigation frequency.";
      case 'cold':
        return "Low temperature. Protect crops from frost.";
      default:
        return "Weather looks normal. Continue regular farming practices.";
    }
  }

  static String _defaultSoilTip(String soilType) {
    switch (soilType.toLowerCase()) {
      case 'sandy':
        return "Sandy soil drains quickly. Increase organic matter.";
      case 'clay':
        return "Clay soil retains water. Avoid over-irrigation.";
      case 'loamy':
        return "Loamy soil is ideal. Maintain balanced nutrients.";
      default:
        return "Test soil regularly for better yield.";
    }
  }
}