import 'dart:convert';
import 'package:http/http.dart' as http;
import '../../core/network/network_config.dart';

class PredictionService {
  static const Duration _timeout = Duration(seconds: 10);

  Future<Map<String, dynamic>> _getWithFallback(String endpoint) async {
    Exception? lastError;
    for (final base in NetworkConfig.backendApiBaseCandidates) {
      try {
        final response =
            await http.get(Uri.parse('$base$endpoint')).timeout(_timeout);
        if (response.statusCode == 200) {
          return json.decode(response.body) as Map<String, dynamic>;
        }
        lastError = Exception('HTTP ${response.statusCode}: ${response.body}');
      } catch (e) {
        lastError = Exception(e.toString());
      }
    }
    throw Exception(
        'Failed to load prediction: ${lastError ?? 'all endpoints failed'}');
  }

  Future<Map<String, dynamic>> getWeatherPrediction(String location) async {
    return _getWithFallback('/predictions/weather?location=$location');
  }

  Future<Map<String, dynamic>> getSoilPrediction(int cropId) async {
    return _getWithFallback('/predictions/soil?cropId=$cropId');
  }

  Future<Map<String, dynamic>> getYieldPrediction(int cropId) async {
    return _getWithFallback('/predictions/yield?cropId=$cropId');
  }
}
