import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:krishi_app/core/constants/api_endpoints.dart';

class FertilizerAdvisoryService {
  FertilizerAdvisoryService._();

  /// 🌱 NPK Fertilizer Advisory
  static Future<FertilizerAdvisoryResult> getFertilizerAdvisory({
    required String crop,
    required String soilType,
    required double nitrogen,
    required double phosphorus,
    required double potassium,
    required double ph,
  }) async {
    try {
      final response = await http.post(
        Uri.parse(ApiEndpoints.fertilizerAdvisory),
        headers: {
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          "crop": crop,
          "soil_type": soilType,
          "npk": {
            "n": nitrogen,
            "p": phosphorus,
            "k": potassium,
          },
          "ph": ph,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);

        return FertilizerAdvisoryResult.fromJson(data);
      } else {
        return _fallbackAdvisory(crop);
      }
    } catch (e) {
      return _fallbackAdvisory(crop);
    }
  }

  /// 🧠 Backup advisory (offline / API failure)
  static FertilizerAdvisoryResult _fallbackAdvisory(String crop) {
    return FertilizerAdvisoryResult(
      recommendation:
      "Balanced NPK fertilizer is recommended for $crop. Apply organic compost along with urea and potash in split doses.",
      nitrogenAdvice: "Apply nitrogen in split doses to avoid leaching.",
      phosphorusAdvice:
      "Phosphorus should be applied during early crop growth.",
      potassiumAdvice:
      "Potassium improves disease resistance and crop quality.",
      confidence: 0.65,
    );
  }
}

/// 🔹 MODEL CLASS
class FertilizerAdvisoryResult {
  final String recommendation;
  final String nitrogenAdvice;
  final String phosphorusAdvice;
  final String potassiumAdvice;
  final double confidence;

  FertilizerAdvisoryResult({
    required this.recommendation,
    required this.nitrogenAdvice,
    required this.phosphorusAdvice,
    required this.potassiumAdvice,
    required this.confidence,
  });

  factory FertilizerAdvisoryResult.fromJson(Map<String, dynamic> json) {
    return FertilizerAdvisoryResult(
      recommendation: json['recommendation'] ?? '',
      nitrogenAdvice: json['nitrogen'] ?? '',
      phosphorusAdvice: json['phosphorus'] ?? '',
      potassiumAdvice: json['potassium'] ?? '',
      confidence:
      json['confidence'] != null ? json['confidence'].toDouble() : 0.0,
    );
  }
}