import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:krishi_app/core/network/api_client.dart';

/// Weather via Open-Meteo (FREE) - no API key required.
class WeatherService {
  static const Duration _timeout = Duration(seconds: 12);

  Future<Map<String, dynamic>> getForecast({
    String? location,
    double? lat,
    double? lon,
  }) async {
    final q = <String, String>{};
    if (location != null && location.isNotEmpty) q['location'] = location;
    if (lat != null) q['latitude'] = lat.toString();
    if (lon != null) q['longitude'] = lon.toString();
    final query = q.isEmpty
        ? ''
        : '?${q.entries.map((e) => '${e.key}=${Uri.encodeComponent(e.value)}').join('&')}';

    try {
      return await ApiClient.mlGet('/weather/predict$query');
    } catch (localError) {
      return _fetchOpenMeteoFallback(
        location: location,
        lat: lat,
        lon: lon,
        localError: localError,
      );
    }
  }

  Future<Map<String, dynamic>> _fetchOpenMeteoFallback({
    String? location,
    double? lat,
    double? lon,
    required Object localError,
  }) async {
    try {
      final coords = await _resolveCoordinates(
        location: location,
        lat: lat,
        lon: lon,
      );
      final latitude = coords['latitude']!;
      final longitude = coords['longitude']!;

      final uri = Uri.https('api.open-meteo.com', '/v1/forecast', {
        'latitude': latitude.toString(),
        'longitude': longitude.toString(),
        'current': 'temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m',
        'daily': 'temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max',
        'forecast_days': '7',
        'timezone': 'auto',
      });

      final response = await http.get(uri).timeout(_timeout);
      if (response.statusCode != 200) {
        throw Exception('Open-Meteo HTTP ${response.statusCode}');
      }

      final data = json.decode(response.body) as Map<String, dynamic>;
      final current = (data['current'] as Map?)?.cast<String, dynamic>() ?? {};
      final daily = (data['daily'] as Map?)?.cast<String, dynamic>() ?? {};

      final dates = (daily['time'] as List?) ?? const [];
      final maxTemps = (daily['temperature_2m_max'] as List?) ?? const [];
      final minTemps = (daily['temperature_2m_min'] as List?) ?? const [];
      final precipitations = (daily['precipitation_sum'] as List?) ?? const [];
      final precipProb =
          (daily['precipitation_probability_max'] as List?) ?? const [];

      final forecast = <Map<String, dynamic>>[];
      for (var i = 0; i < dates.length; i++) {
        forecast.add({
          'date': dates[i],
          'temp_max': i < maxTemps.length ? maxTemps[i] : null,
          'temp_min': i < minTemps.length ? minTemps[i] : null,
          'precipitation': i < precipitations.length ? precipitations[i] : 0,
          'precipitation_probability':
              i < precipProb.length ? precipProb[i] : 0,
        });
      }

      final weatherCode = _asInt(current['weather_code']);
      return {
        'temperature': _asDouble(current['temperature_2m']) ?? 0.0,
        'humidity': _asDouble(current['relative_humidity_2m']) ?? 0.0,
        'precipitation': _asDouble(current['precipitation']) ?? 0.0,
        'wind_speed': _asDouble(current['wind_speed_10m']) ?? 0.0,
        'condition': _weatherCodeToText(weatherCode),
        'forecast': forecast,
        'latitude': latitude,
        'longitude': longitude,
        'source': 'open-meteo-direct-fallback',
      };
    } catch (fallbackError) {
      throw Exception(
        'Failed to load weather data. Local backend error: $localError. '
        'Fallback API error: $fallbackError',
      );
    }
  }

  Future<Map<String, double>> _resolveCoordinates({
    String? location,
    double? lat,
    double? lon,
  }) async {
    if (lat != null && lon != null) {
      return {'latitude': lat, 'longitude': lon};
    }

    final query = (location ?? '').trim();
    if (query.isEmpty) {
      throw Exception('Provide a location or allow GPS.');
    }

    final uri = Uri.https('geocoding-api.open-meteo.com', '/v1/search', {
      'name': query,
      'count': '1',
      'language': 'en',
      'format': 'json',
    });

    final response = await http.get(uri).timeout(_timeout);
    if (response.statusCode != 200) {
      throw Exception('Geocoding failed with HTTP ${response.statusCode}');
    }

    final body = json.decode(response.body) as Map<String, dynamic>;
    final results = (body['results'] as List?) ?? const [];
    if (results.isEmpty) {
      throw Exception('Location not found: $query');
    }

    final top = (results.first as Map).cast<String, dynamic>();
    final latitude = _asDouble(top['latitude']);
    final longitude = _asDouble(top['longitude']);
    if (latitude == null || longitude == null) {
      throw Exception('Invalid geocoding response for $query');
    }
    return {'latitude': latitude, 'longitude': longitude};
  }

  String _weatherCodeToText(int? code) {
    switch (code) {
      case 0:
        return 'Clear sky';
      case 1:
      case 2:
      case 3:
        return 'Partly cloudy';
      case 45:
      case 48:
        return 'Fog';
      case 51:
      case 53:
      case 55:
        return 'Drizzle';
      case 61:
      case 63:
      case 65:
        return 'Rain';
      case 66:
      case 67:
        return 'Freezing rain';
      case 71:
      case 73:
      case 75:
        return 'Snow';
      case 80:
      case 81:
      case 82:
        return 'Rain showers';
      case 95:
        return 'Thunderstorm';
      case 96:
      case 99:
        return 'Thunderstorm with hail';
      default:
        return 'Data unavailable';
    }
  }

  double? _asDouble(Object? value) {
    if (value is num) return value.toDouble();
    if (value is String) return double.tryParse(value);
    return null;
  }

  int? _asInt(Object? value) {
    if (value is int) return value;
    if (value is num) return value.toInt();
    if (value is String) return int.tryParse(value);
    return null;
  }
}
