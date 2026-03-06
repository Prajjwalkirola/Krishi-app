import 'package:flutter/material.dart';
import 'package:krishi_app/core/services/location_service.dart';
import 'package:krishi_app/features/weather/weather_service.dart';

class WeatherScreen extends StatefulWidget {
  const WeatherScreen({super.key});

  @override
  State<WeatherScreen> createState() => _WeatherScreenState();
}

class _WeatherScreenState extends State<WeatherScreen> {
  final _locationController = TextEditingController();
  final _weatherService = WeatherService();
  Future<Map<String, dynamic>>? _predictionFuture;

  String _friendlyError(Object? error) {
    final raw = (error ?? '').toString();
    if (raw.contains('127.0.0.1:8000') || raw.contains('10.0.2.2:8000')) {
      return 'Unable to reach local weather service. Please check backend/network and retry.';
    }
    if (raw.contains('Location not found')) {
      return 'Location not found. Please enter a nearby city or district name.';
    }
    if (raw.contains('Provide a location or allow GPS')) {
      return 'Please enter a location or allow location permission.';
    }
    return 'Failed to fetch weather. Please retry in a moment.';
  }

  void _getPrediction() {
    if (_locationController.text.trim().isNotEmpty) {
      setState(() {
        _predictionFuture = _weatherService.getForecast(
          location: _locationController.text.trim(),
        );
      });
    }
  }

  Future<void> _useMyLocation() async {
    final pos = await LocationService.getCurrentLocation();
    if (pos == null || !mounted) return;
    setState(() {
      _predictionFuture = _weatherService.getForecast(
        lat: pos.latitude,
        lon: pos.longitude,
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Weather Prediction')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            TextField(
              controller: _locationController,
              decoration: const InputDecoration(
                labelText: 'Enter Location',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: ElevatedButton(
                    onPressed: _getPrediction,
                    child: const Text('Get Forecast'),
                  ),
                ),
                const SizedBox(width: 12),
                OutlinedButton.icon(
                  onPressed: _useMyLocation,
                  icon: const Icon(Icons.my_location, size: 18),
                  label: const Text('My Location'),
                ),
              ],
            ),
            const SizedBox(height: 16),
            if (_predictionFuture != null)
              Expanded(
                child: FutureBuilder<Map<String, dynamic>>(
                  future: _predictionFuture,
                  builder: (context, snapshot) {
                    if (snapshot.connectionState == ConnectionState.waiting) {
                      return const Center(child: CircularProgressIndicator());
                    }

                    if (snapshot.hasError) {
                      return Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(Icons.error, size: 48, color: Colors.red),
                            const SizedBox(height: 16),
                            Text(
                              _friendlyError(snapshot.error),
                              textAlign: TextAlign.center,
                              style: const TextStyle(color: Colors.red),
                            ),
                            const SizedBox(height: 16),
                            ElevatedButton(
                              onPressed: _getPrediction,
                              child: const Text('Retry'),
                            ),
                          ],
                        ),
                      );
                    }

                    if (snapshot.hasData) {
                      final data = snapshot.data!;
                      final forecast = (data['forecast'] as List?) ?? const [];
                      return SingleChildScrollView(
                        padding: const EdgeInsets.all(16.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Temperature: ${data['temperature'] ?? 'N/A'} deg C',
                              style: const TextStyle(fontSize: 18),
                            ),
                            Text('Humidity: ${data['humidity'] ?? 'N/A'}%'),
                            Text(
                              'Precipitation: ${data['precipitation'] ?? 'N/A'} mm',
                            ),
                            Text('Wind: ${data['wind_speed'] ?? 'N/A'} km/h'),
                            Text('Condition: ${data['condition'] ?? 'N/A'}'),
                            if (forecast.isNotEmpty) ...[
                              const SizedBox(height: 16),
                              const Text(
                                '7-Day Forecast',
                                style: TextStyle(fontWeight: FontWeight.bold),
                              ),
                              ...forecast.take(7).map((f) {
                                final m = Map<String, dynamic>.from(f as Map);
                                return Padding(
                                  padding: const EdgeInsets.only(top: 4),
                                  child: Text(
                                    '${m['date']}: ${m['temp_max'] ?? '-'} deg/${m['temp_min'] ?? '-'} deg '
                                    'Rain: ${m['precipitation'] ?? 0}mm',
                                    style: const TextStyle(fontSize: 13),
                                  ),
                                );
                              }),
                            ],
                          ],
                        ),
                      );
                    }

                    return const Center(
                      child: Text('Enter a location to get a prediction.'),
                    );
                  },
                ),
              ),
          ],
        ),
      ),
    );
  }
}
