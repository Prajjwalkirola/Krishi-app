import 'dart:convert';
import 'package:http/http.dart' as http;

class VoiceCommandService {
  final String baseUrl;

  VoiceCommandService({required this.baseUrl});

  Future<List<Map<String, dynamic>>> getCallHistory(int farmerId) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/calls/history/$farmerId'),
      );

      if (response.statusCode == 200) {
        return List<Map<String, dynamic>>.from(json.decode(response.body));
      }
      return [];
    } catch (e) {
      print('Error fetching call history: $e');
      return [];
    }
  }

  Future<Map<String, dynamic>> scheduleAlert({
    required int farmerId,
    required String alertType,
    required String priority,
    required String message,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/calls/alert'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'farmerId': farmerId,
          'alertType': alertType,
          'priority': priority,
          'message': message,
        }),
      );

      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      return {'success': false, 'error': 'Failed to schedule alert'};
    } catch (e) {
      return {'success': false, 'error': e.toString()};
    }
  }

  Future<Map<String, dynamic>> getCallAnalytics() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/calls/analytics'),
      );

      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      return {};
    } catch (e) {
      print('Error fetching analytics: $e');
      return {};
    }
  }
}
