import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../../core/services/location_service.dart';
import '../prediction/soil_service.dart';
import '../crop/crop_list_screen.dart';
import '../prediction/weather_screen.dart';
import '../prediction/soil_screen.dart';
import '../prediction/yield_screen.dart';
import '../task/task_calender_screen.dart';

class EnhancedDashboardScreen extends StatefulWidget {
  const EnhancedDashboardScreen({super.key});

  @override
  State<EnhancedDashboardScreen> createState() =>
      _EnhancedDashboardScreenState();
}

class _EnhancedDashboardScreenState extends State<EnhancedDashboardScreen> {
  final SoilService _soilService = SoilService();
  Position? _currentPosition;
  Map<String, dynamic>? _soilData;
  Map<String, dynamic>? _weatherData;
  bool _isLoading = true;

  // Keys for SharedPreferences
  static const String _locationAskedKey = 'location_permission_asked';
  static const String _locationGrantedKey = 'location_permission_granted';

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _handleLocationAccess();
    });
  }

  Future<void> _handleLocationAccess() async {
    // Check SharedPreferences for previous permission status
    final prefs = await SharedPreferences.getInstance();
    final hasAskedBefore = prefs.getBool(_locationAskedKey) ?? false;
    final wasGranted = prefs.getBool(_locationGrantedKey) ?? false;

    // If user previously denied, don't ask again - use cached data or skip
    if (hasAskedBefore && !wasGranted) {
      setState(() {
        _isLoading = false;
      });
      return;
    }

    // If user previously granted, try to get location directly
    if (hasAskedBefore && wasGranted) {
      await _initializeLocationAndData();
      return;
    }

    // First time asking - show dialog
    final result = await showDialog<bool>(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: const Text('Location Access'),
          content: const Text(
            'This app needs access to your location to provide personalized farming insights. Do you want to allow location access?',
          ),
          actions: <Widget>[
            TextButton(
              onPressed: () => Navigator.of(context).pop(false),
              child: const Text('Deny'),
            ),
            TextButton(
              onPressed: () => Navigator.of(context).pop(true),
              child: const Text('Allow'),
            ),
          ],
        );
      },
    );

    // Save the permission status
    await prefs.setBool(_locationAskedKey, true);
    await prefs.setBool(_locationGrantedKey, result == true);

    if (result == true) {
      await _initializeLocationAndData();
    } else {
      setState(() {
        _isLoading = false;
      });
    }
  }

  Future<void> _initializeLocationAndData() async {
    try {
      // Get location permission and current position
      bool hasPermission = await LocationService.requestLocationPermission();
      if (hasPermission) {
        _currentPosition = await LocationService.getCurrentLocation();

        if (_currentPosition != null) {
          // Get soil analysis based on location
          _soilData = await _soilService.getSoilAnalysis(1); // Default crop ID

          // Get weather data for location
          String locationString =
              '${_currentPosition!.latitude},${_currentPosition!.longitude}';
          _weatherData = await _soilService.getWeatherPrediction(
            locationString,
          );
        }
      }
    } catch (e) {
      print('Error initializing data: $e');
      // Even on error, set loading to false to show error state
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Krishi Smart Dashboard"),
        actions: [
          IconButton(
            icon: const Icon(Icons.location_on),
            onPressed: () async {
              Position? pos = await LocationService.getCurrentLocation();
              if (pos != null) {
                setState(() {
                  _currentPosition = pos;
                });
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(
                    content: Text(
                      'Location: ${pos.latitude}, ${pos.longitude}',
                    ),
                  ),
                );
              }
            },
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Location Status Card
                  _buildLocationCard(),

                  const SizedBox(height: 20),

                  // Soil Analysis Card
                  _buildSoilCard(),

                  const SizedBox(height: 20),

                  // Weather Card
                  _buildWeatherCard(),

                  const SizedBox(height: 20),

                  // Quick Actions Grid
                  _buildQuickActions(),

                  const SizedBox(height: 20),

                  // Recent Activity
                  _buildRecentActivity(),
                ],
              ),
            ),
    );
  }

  Widget _buildLocationCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  _currentPosition != null
                      ? Icons.location_on
                      : Icons.location_off,
                  color: _currentPosition != null ? Colors.green : Colors.red,
                ),
                const SizedBox(width: 8),
                Text(
                  'Location Status',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              _currentPosition != null
                  ? 'Lat: ${_currentPosition!.latitude.toStringAsFixed(4)}, Lng: ${_currentPosition!.longitude.toStringAsFixed(4)}'
                  : 'Location not available. Please enable GPS.',
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSoilCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.science, color: Colors.brown),
                const SizedBox(width: 8),
                Text(
                  'Soil Analysis',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ],
            ),
            const SizedBox(height: 8),
            if (_soilData != null) ...[
              Text('Type: ${_soilData!['soil_type']}'),
              Text('pH: ${_soilData!['ph_level']}'),
              Text('Moisture: ${_soilData!['moisture']}%'),
              if (_soilData!['recommendations'] != null)
                Text('Recommendation: ${_soilData!['recommendations']}'),
            ] else ...[
              const Text('Soil data not available'),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildWeatherCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.wb_sunny, color: Colors.orange),
                const SizedBox(width: 8),
                Text(
                  'Weather Forecast',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ],
            ),
            const SizedBox(height: 8),
            if (_weatherData != null) ...[
              Text('Temperature: ${_weatherData!['temperature']}°C'),
              Text('Humidity: ${_weatherData!['humidity']}%'),
              Text('Precipitation: ${_weatherData!['precipitation']}mm'),
            ] else ...[
              const Text('Weather data not available'),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildQuickActions() {
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      children: [
        _buildActionCard('My Crops', Icons.grass, () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const CropListScreen()),
          );
        }),
        _buildActionCard('Weather', Icons.wb_sunny, () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const WeatherScreen()),
          );
        }),
        _buildActionCard('Soil Test', Icons.science, () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const SoilScreen()),
          );
        }),
        _buildActionCard('Yield Predict', Icons.trending_up, () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const YieldScreen()),
          );
        }),
        _buildActionCard('Task Calendar', Icons.calendar_today, () {
          Navigator.push(
            context,
            MaterialPageRoute(
              builder: (_) => const TaskCalendarScreen(cropId: 1),
            ),
          );
        }),
        _buildActionCard('Disease Detect', Icons.search, () {
          // Navigate to disease detection screen
        }),
      ],
    );
  }

  Widget _buildActionCard(String title, IconData icon, VoidCallback onTap) {
    return Card(
      elevation: 2,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, size: 32, color: Theme.of(context).primaryColor),
              const SizedBox(height: 8),
              Text(
                title,
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildRecentActivity() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Recent Activity',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 8),
            _buildActivityItem('Soil analysis completed', '2 hours ago'),
            _buildActivityItem('Weather data updated', '4 hours ago'),
            _buildActivityItem('Crop health check performed', '1 day ago'),
          ],
        ),
      ),
    );
  }

  Widget _buildActivityItem(String activity, String time) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4.0),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Expanded(child: Text(activity)),
          Text(time, style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    );
  }
}
