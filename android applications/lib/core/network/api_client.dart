import 'dart:convert';
import 'package:http/http.dart' as http;
import 'dart:developer' as developer;
import 'package:shared_preferences/shared_preferences.dart';
import 'network_config.dart';

class ApiClient {
  static String get baseUrl => NetworkConfig.backendApiBase;

  static String get mlServiceUrl => NetworkConfig.mlBase;

  static const Duration _cacheTtl = Duration(hours: 6);
  static const Duration _timeout = Duration(seconds: 10);

  static String _cacheKey(String url) =>
      'api_cache_${url.replaceAll(RegExp(r'[^a-zA-Z0-9]'), '_')}';

  static Future<void> _saveCache(String url, String body) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(
        _cacheKey(url),
        json.encode({
          'savedAt': DateTime.now().toIso8601String(),
          'body': body,
        }));
  }

  static Future<Map<String, dynamic>?> _loadCache(String url) async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_cacheKey(url));
    if (raw == null) return null;
    try {
      final map = json.decode(raw) as Map<String, dynamic>;
      final savedAt = DateTime.tryParse(map['savedAt']?.toString() ?? '');
      if (savedAt == null) return null;
      if (DateTime.now().difference(savedAt) > _cacheTtl) return null;
      final body = map['body']?.toString();
      if (body == null || body.isEmpty) return null;
      return json.decode(body) as Map<String, dynamic>;
    } catch (_) {
      return null;
    }
  }

  static Future<Map<String, dynamic>> _decodeMap(String responseBody) async {
    final decoded = json.decode(responseBody);
    if (decoded is Map<String, dynamic>) return decoded;
    if (decoded is Map) return Map<String, dynamic>.from(decoded);
    throw Exception('Invalid API response format: expected object');
  }

  static Future<Map<String, dynamic>> _getWithFallback({
    required String endpoint,
    required List<String> baseCandidates,
    required String logPrefix,
  }) async {
    Exception? lastError;
    for (final base in baseCandidates) {
      final url = '$base$endpoint';
      try {
        developer.log('$logPrefix GET: $url', name: 'ApiClient');
        final response = await http.get(Uri.parse(url)).timeout(_timeout);
        developer.log(
          '$logPrefix Response: ${response.statusCode}',
          name: 'ApiClient',
        );
        if (response.statusCode == 200) {
          await _saveCache(url, response.body);
          return _decodeMap(response.body);
        }
        throw Exception(
          '$logPrefix Error ${response.statusCode}: ${response.body}',
        );
      } catch (e) {
        final cached = await _loadCache(url);
        if (cached != null) {
          developer.log(
            'Using cached $logPrefix response for $url',
            name: 'ApiClient',
          );
          return cached;
        }
        lastError = Exception(e.toString());
        developer.log(
          '$logPrefix failed for $url: $e',
          name: 'ApiClient',
          error: e,
        );
      }
    }
    throw Exception('Network Error: ${lastError ?? 'all endpoints failed'}');
  }

  static Future<Map<String, dynamic>> _postWithFallback({
    required String endpoint,
    required Map<String, dynamic> body,
    required List<String> baseCandidates,
    required String logPrefix,
  }) async {
    Exception? lastError;
    for (final base in baseCandidates) {
      final url = '$base$endpoint';
      try {
        developer.log('$logPrefix POST: $url', name: 'ApiClient');
        final response = await http
            .post(
              Uri.parse(url),
              headers: {'Content-Type': 'application/json'},
              body: json.encode(body),
            )
            .timeout(_timeout);
        developer.log(
          '$logPrefix Response: ${response.statusCode}',
          name: 'ApiClient',
        );
        if (response.statusCode == 200 || response.statusCode == 201) {
          return _decodeMap(response.body);
        }
        throw Exception(
          '$logPrefix Error ${response.statusCode}: ${response.body}',
        );
      } catch (e) {
        lastError = Exception(e.toString());
        developer.log(
          '$logPrefix failed for $url: $e',
          name: 'ApiClient',
          error: e,
        );
      }
    }
    throw Exception('Network Error: ${lastError ?? 'all endpoints failed'}');
  }

  static Future<Map<String, dynamic>> get(String endpoint) async {
    return _getWithFallback(
      endpoint: endpoint,
      baseCandidates: NetworkConfig.backendApiBaseCandidates,
      logPrefix: 'API',
    );
  }

  static Future<Map<String, dynamic>> post(
    String endpoint,
    Map<String, dynamic> body,
  ) async {
    return _postWithFallback(
      endpoint: endpoint,
      body: body,
      baseCandidates: NetworkConfig.backendApiBaseCandidates,
      logPrefix: 'API',
    );
  }

  static Future<Map<String, dynamic>> mlGet(String endpoint) async {
    return _getWithFallback(
      endpoint: endpoint,
      baseCandidates: NetworkConfig.mlBaseCandidates,
      logPrefix: 'ML API',
    );
  }

  static Future<Map<String, dynamic>> mlPost(
    String endpoint,
    Map<String, dynamic> body,
  ) async {
    return _postWithFallback(
      endpoint: endpoint,
      body: body,
      baseCandidates: NetworkConfig.mlBaseCandidates,
      logPrefix: 'ML API',
    );
  }
}
