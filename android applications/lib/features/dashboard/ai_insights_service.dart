import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:krishi_app/core/network/api_client.dart';

class AIInsightsService {
  AIInsightsService({String? baseUrl});

  Future<Map<String, dynamic>> getPageInsights(
    String pageContext,
    String userId,
    Map<String, dynamic> userData,
  ) async {
    try {
      final url = '${ApiClient.baseUrl}/ai/insights/$pageContext';
      final response = await http.post(
        Uri.parse(url),
        headers: {
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'user_id': userId, 'user_data': userData}),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception('Failed to get AI insights: ${response.statusCode}');
      }
    } catch (e) {
      // Return fallback insights
      return _getFallbackInsights(pageContext);
    }
  }

  Future<Map<String, dynamic>> getDashboardInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('dashboard', userId, userData);
  }

  Future<Map<String, dynamic>> getCropInsights(
    String userId,
    String cropId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('crop/$cropId', userId, userData);
  }

  Future<Map<String, dynamic>> getWeatherInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('weather', userId, userData);
  }

  Future<Map<String, dynamic>> getSoilInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('soil', userId, userData);
  }

  Future<Map<String, dynamic>> getDiseaseInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('disease', userId, userData);
  }

  Future<Map<String, dynamic>> getYieldInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('yield', userId, userData);
  }

  Future<Map<String, dynamic>> getTaskInsights(
    String userId,
    Map<String, dynamic> userData,
  ) async {
    return getPageInsights('tasks', userId, userData);
  }

  Map<String, dynamic> _getFallbackInsights(String pageContext) {
    final fallbackMessages = {
      'dashboard': {
        'page': 'dashboard',
        'insights': [
          {
            'type': 'priority',
            'title': 'Daily Farm Check',
            'message': 'Monitor your crops for any signs of stress or disease',
            'priority': 'high',
          },
          {
            'type': 'insight',
            'title': 'Weather Alert',
            'message': 'Check local weather forecast for irrigation planning',
            'priority': 'medium',
          },
        ],
        'timestamp': DateTime.now().toIso8601String(),
        'fallback': true,
      },
      'crop_management': {
        'page': 'crop_management',
        'insights': [
          {
            'type': 'health',
            'title': 'Crop Monitoring',
            'message': 'Regular monitoring helps detect issues early',
            'priority': 'medium',
          },
        ],
        'timestamp': DateTime.now().toIso8601String(),
        'fallback': true,
      },
      'weather': {
        'page': 'weather',
        'insights': [
          {
            'type': 'weather',
            'title': 'Weather Planning',
            'message':
                'Weather conditions affect farming activities significantly',
            'priority': 'medium',
          },
        ],
        'timestamp': DateTime.now().toIso8601String(),
        'fallback': true,
      },
    };

    return fallbackMessages[pageContext] ??
        {
          'page': pageContext,
          'insights': [
            {
              'type': 'info',
              'title': 'AI Insights',
              'message': 'Smart insights are being prepared for this page',
              'priority': 'low',
            },
          ],
          'timestamp': DateTime.now().toIso8601String(),
          'fallback': true,
        };
  }
}
