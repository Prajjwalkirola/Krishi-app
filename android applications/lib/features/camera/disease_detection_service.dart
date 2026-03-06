import 'dart:convert';
import 'dart:io';
import 'dart:developer' as developer;
import '../../core/network/api_client.dart';

class DiseaseDetectionService {
  Future<Map<String, dynamic>> detectDisease(
    File image,
    double latitude,
    double longitude,
    {String? cropType, String? cropId}
  ) async {
    try {
      developer.log(
        'Starting disease detection for image: ${image.path}',
        name: 'DiseaseDetectionService',
      );

      final bytes = await image.readAsBytes();
      final base64Image = base64Encode(bytes);

      developer.log(
        'Image encoded to base64, size: ${base64Image.length}',
        name: 'DiseaseDetectionService',
      );

      // First-pass computer vision check: crop presence + image quality.
      final visionResult = await ApiClient.mlPost('/vision/analyze-frame', {
        'image_data': base64Image,
        'session_id': 'mobile-camera',
        'frame_index': DateTime.now().millisecondsSinceEpoch,
      });
      final isCropImage = visionResult['is_crop_image'] == true;
      if (!isCropImage) {
        return {
          'disease_detected': false,
          'disease_name': 'Image Not Clear',
          'confidence': 0.0,
          'severity': 'none',
          'analysis_status': 'rejected',
          'rejection_reason':
              visionResult['recommendation'] ?? 'Please capture a crop leaf image.',
          'is_crop_image': false,
          'treatment_recommendations': const <String>[],
          'preventive_measures': const <String>[],
          'affected_area_percentage': 0.0,
          'ai_advice': visionResult['recommendation'] ??
              'Please retake image with clear crop leaf focus.',
          'vision': visionResult,
        };
      }

      // Call ML Service for disease detection
      final payload = <String, dynamic>{
        'image_data': base64Image,
        'location': {
          'latitude': latitude,
          'longitude': longitude,
        },
      };
      if (cropType != null && cropType.trim().isNotEmpty) {
        payload['crop_type'] = cropType.trim();
      }
      final mlResult = await ApiClient.mlPost('/disease/detect', payload);
      final normalized = _normalizeMlDiseaseResult({
        ...mlResult,
        'vision': visionResult,
      });

      developer.log(
        'ML Service response keys: ${normalized.keys}',
        name: 'DiseaseDetectionService',
      );

      // Optionally store in backend database
      try {
        await _storeDetectionResult(normalized, latitude, longitude, cropId: cropId);
      } catch (e) {
        developer.log(
          'Warning: Failed to store result in backend: $e',
          name: 'DiseaseDetectionService',
          error: e,
        );
        // Continue even if backend storage fails
      }

      return normalized;
    } catch (e) {
      developer.log(
        'Error in disease detection: $e',
        name: 'DiseaseDetectionService',
        error: e,
      );
      rethrow;
    }
  }

  // Store detection result in backend database
  Future<void> _storeDetectionResult(
    Map<String, dynamic> result,
    double latitude,
    double longitude,
    {String? cropId}
  ) async {
    try {
      await ApiClient.post('/disease/save', {
        'disease_name': result['disease_name'],
        'confidence': result['confidence'],
        'severity': result['severity'],
        'affected_area_percentage': result['affected_area_percentage'],
        if (cropId != null && cropId.trim().isNotEmpty) 'crop_id': cropId.trim(),
        'location': {
          'latitude': latitude,
          'longitude': longitude,
        },
        'timestamp': DateTime.now().toIso8601String(),
      });

      developer.log(
        'Result stored in backend successfully',
        name: 'DiseaseDetectionService',
      );
    } catch (e) {
      developer.log(
        'Error storing result in backend: $e',
        name: 'DiseaseDetectionService',
        error: e,
      );
      rethrow;
    }
  }

  Map<String, dynamic> _normalizeMlDiseaseResult(
      Map<String, dynamic> mlResult) {
    final remedies = _toStringList(
      mlResult['remedies'] ?? mlResult['treatment_recommendations'],
    );
    final precautions = _toStringList(
      mlResult['precautions'] ?? mlResult['preventive_measures'],
    );

    final diseaseName = (mlResult['disease_name'] ??
            mlResult['diseaseName'] ??
            (mlResult['disease_detected'] == false ? 'Healthy' : 'Unknown'))
        .toString();
    final analysisStatus =
        (mlResult['analysis_status'] ?? 'ok').toString().trim().toLowerCase();
    final rejectionReason =
        (mlResult['rejection_reason'] ?? '').toString().trim();
    final isRejected = analysisStatus == 'rejected' ||
        analysisStatus == 'low_confidence' ||
        analysisStatus == 'model_unavailable';
    final normalizedDiseaseName =
        isRejected ? (analysisStatus == 'rejected' ? 'Image Not Clear' : 'Unknown') : diseaseName;

    return {
      ...mlResult,
      'disease_name': normalizedDiseaseName,
      'confidence': _toDouble(mlResult['confidence']),
      'severity': (mlResult['severity'] ??
          (normalizedDiseaseName.toLowerCase() == 'healthy' ? 'none' : 'moderate')),
      'treatment_recommendations': remedies,
      'preventive_measures': precautions,
      'affected_area_percentage': _toDouble(mlResult['affected_area_percentage']),
      'analysis_status': analysisStatus,
      'rejection_reason': rejectionReason,
      'is_crop_image': mlResult['is_crop_image'],
      'vision': mlResult['vision'],
      'ai_advice': mlResult['ai_advice'] ??
          (rejectionReason.isNotEmpty
              ? rejectionReason
              : 'Follow recommended crop protection steps and monitor daily.'),
    };
  }

  List<String> _toStringList(dynamic value) {
    if (value == null) return <String>[];
    if (value is List) {
      return value
          .map((e) => e?.toString().trim() ?? '')
          .where((e) => e.isNotEmpty)
          .toList();
    }
    final text = value.toString().trim();
    if (text.isEmpty) return <String>[];
    return <String>[text];
  }

  double _toDouble(dynamic value) {
    if (value is num) return value.toDouble();
    return double.tryParse(value?.toString() ?? '') ?? 0.0;
  }
}
