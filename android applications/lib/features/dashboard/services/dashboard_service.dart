import 'package:krishi_app/core/network/api_client.dart';

class DashboardService {
  static Future<Map<String, dynamic>> fetchDashboard() async {
    return await ApiClient.get("/dashboard");
  }
}