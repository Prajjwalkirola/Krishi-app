import 'dart:convert';
import 'package:http/http.dart' as http;
import 'crop_model.dart';
import '../../core/network/network_config.dart';

class CropService {
  static const Duration _timeout = Duration(seconds: 10);

  Future<http.Response> _requestWithFallback(
    String method,
    String endpoint, {
    Map<String, dynamic>? body,
  }) async {
    Exception? lastError;
    for (final base in NetworkConfig.backendApiBaseCandidates) {
      final uri = Uri.parse('$base$endpoint');
      try {
        switch (method) {
          case 'GET':
            return await http.get(uri).timeout(_timeout);
          case 'POST':
            return await http
                .post(
                  uri,
                  headers: {'Content-Type': 'application/json'},
                  body: json.encode(body ?? {}),
                )
                .timeout(_timeout);
          case 'PUT':
            return await http
                .put(
                  uri,
                  headers: {'Content-Type': 'application/json'},
                  body: json.encode(body ?? {}),
                )
                .timeout(_timeout);
          case 'DELETE':
            return await http.delete(uri).timeout(_timeout);
          default:
            throw Exception('Unsupported method: $method');
        }
      } catch (e) {
        lastError = Exception(e.toString());
      }
    }
    throw Exception('Network error: ${lastError ?? 'all endpoints failed'}');
  }

  Future<List<Crop>> getCrops() async {
    final response = await _requestWithFallback('GET', '/crops');

    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body);
      return data.map((json) => Crop.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load crops');
    }
  }

  Future<Crop> getCrop(int id) async {
    final response = await _requestWithFallback('GET', '/crops/$id');

    if (response.statusCode == 200) {
      return Crop.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to load crop');
    }
  }

  Future<Crop> addCrop(Crop crop) async {
    final farmerId = await _ensureFarmerId(crop.farmerId);
    final payload = crop.toJson();
    payload['farmerId'] = farmerId;

    final response = await _requestWithFallback(
      'POST',
      '/crops',
      body: payload,
    );

    if (response.statusCode == 200 || response.statusCode == 201) {
      return Crop.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to add crop: ${response.body}');
    }
  }

  Future<Crop> updateCrop(int id, Crop crop) async {
    final response = await _requestWithFallback(
      'PUT',
      '/crops/$id',
      body: crop.toJson(),
    );

    if (response.statusCode == 200) {
      return Crop.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to update crop: ${response.body}');
    }
  }

  Future<void> deleteCrop(int id) async {
    final response = await _requestWithFallback('DELETE', '/crops/$id');

    if (response.statusCode != 200 && response.statusCode != 204) {
      throw Exception('Failed to delete crop: ${response.body}');
    }
  }

  Future<int> _ensureFarmerId(int preferredFarmerId) async {
    final listResponse = await _requestWithFallback('GET', '/farmers');
    if (listResponse.statusCode == 200) {
      final farmers = json.decode(listResponse.body) as List<dynamic>;
      if (farmers.isNotEmpty) {
        for (final farmer in farmers) {
          if (farmer is Map &&
              farmer['id']?.toString() == preferredFarmerId.toString()) {
            return preferredFarmerId;
          }
        }
        final first = farmers.first;
        if (first is Map && first['id'] != null) {
          final id = int.tryParse(first['id'].toString());
          if (id != null) return id;
        }
      }
    }

    final now = DateTime.now().millisecondsSinceEpoch;
    final generatedPhone = '9${(now % 1000000000).toString().padLeft(9, '0')}';
    final createResponse = await _requestWithFallback(
      'POST',
      '/farmers',
      body: {
        'name': 'Default Farmer',
        'phone': generatedPhone,
        'village': 'Unknown',
        'district': 'Unknown',
        'state': 'Unknown',
        'latitude': 0.0,
        'longitude': 0.0,
        'language': 'en',
      },
    );

    if (createResponse.statusCode == 200 || createResponse.statusCode == 201) {
      final created = json.decode(createResponse.body) as Map<String, dynamic>;
      final id = int.tryParse(created['id']?.toString() ?? '');
      if (id != null) return id;
    }

    throw Exception('Failed to resolve farmerId for crop creation');
  }
}
