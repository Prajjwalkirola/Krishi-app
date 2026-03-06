import 'package:krishi_app/core/network/api_client.dart';

/// Service for soil: home test (DIY) and location-based (SoilGrids).
class SoilTestService {
  /// Soil data from SoilGrids (FREE) for given coordinates.
  Future<Map<String, dynamic>> getSoilByLocation(double lat, double lon) async {
    return ApiClient.mlGet('/soil/location?lat=$lat&lon=$lon');
  }

  Future<HomeSoilTestResult> analyzeHomeSoil({
    required double ph,
    required String nitrogen,
    required String phosphorus,
    required String potassium,
    required String soilTexture,
    required String moisture,
    String? cropName,
  }) async {
    try {
      final response = await ApiClient.mlPost(
        '/soil/home-test',
        {
          'ph': ph,
          'nitrogen': nitrogen.toLowerCase(),
          'phosphorus': phosphorus.toLowerCase(),
          'potassium': potassium.toLowerCase(),
          'soil_texture': soilTexture.toLowerCase(),
          'moisture': moisture.toLowerCase(),
          if (cropName != null && cropName.isNotEmpty) 'crop_name': cropName,
        },
      );
      return HomeSoilTestResult.fromJson(response);
    } catch (e) {
      throw Exception('Failed to analyze soil: $e');
    }
  }
}

class HomeSoilTestResult {
  final double soilHealthScore;
  final String fertilityClass;
  final String phStatus;
  final Map<String, dynamic> nutrientSummary;
  final List<String> deficiencies;
  final List<String> recommendations;
  final List<String> fertilizerAdvice;
  final double confidence;

  HomeSoilTestResult({
    required this.soilHealthScore,
    required this.fertilityClass,
    required this.phStatus,
    required this.nutrientSummary,
    required this.deficiencies,
    required this.recommendations,
    required this.fertilizerAdvice,
    required this.confidence,
  });

  factory HomeSoilTestResult.fromJson(Map<String, dynamic> json) {
    return HomeSoilTestResult(
      soilHealthScore: (json['soil_health_score'] ?? 0).toDouble(),
      fertilityClass: json['fertility_class'] ?? 'Unknown',
      phStatus: json['ph_status'] ?? '',
      nutrientSummary: Map<String, dynamic>.from(json['nutrient_summary'] ?? {}),
      deficiencies: List<String>.from(json['deficiencies'] ?? []),
      recommendations: List<String>.from(json['recommendations'] ?? []),
      fertilizerAdvice: List<String>.from(json['fertilizer_advice'] ?? []),
      confidence: (json['confidence'] ?? 0.8).toDouble(),
    );
  }
}
