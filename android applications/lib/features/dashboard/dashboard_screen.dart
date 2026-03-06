import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:krishi_app/core/services/location_service.dart';
import 'package:krishi_app/features/camera/disease_detection_screen.dart';
import 'package:krishi_app/features/crop/crop_list_screen.dart';
import 'package:krishi_app/features/crop/crop_model.dart';
import 'package:krishi_app/features/crop/crop_service.dart';
import 'package:krishi_app/features/market/market_screen.dart';
import 'package:krishi_app/features/prediction/soil_service.dart';
import 'package:krishi_app/features/prediction/weather_screen.dart';
import 'package:krishi_app/features/soil/soil_test_screen.dart';
import 'package:krishi_app/features/task/task_calender_screen.dart';
import 'package:krishi_app/features/task/task_model.dart';
import 'package:krishi_app/features/task/task_service.dart';
import 'package:krishi_app/features/voice/ivr_info_screen.dart';
import 'package:krishi_app/widgets/ai_assistant_fab.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final SoilService _soilService = SoilService();
  final CropService _cropService = CropService();
  final TaskService _taskService = TaskService();

  bool _isLoading = true;
  String? _error;
  DateTime _lastUpdated = DateTime.now();
  String _locationLabel = 'Location unavailable';

  Map<String, dynamic> _weather = {};
  Map<String, dynamic> _soil = {};
  List<Crop> _crops = <Crop>[];
  List<Task> _tasks = <Task>[];

  @override
  void initState() {
    super.initState();
    _refreshDashboard();
  }

  Future<void> _refreshDashboard() async {
    if (mounted) {
      setState(() {
        _isLoading = true;
        _error = null;
      });
    }

    try {
      final position = await LocationService.getCurrentLocation();
      String locationQuery = 'Delhi';
      String locationLabel = 'Delhi';
      if (position != null) {
        locationQuery =
            '${position.latitude.toStringAsFixed(4)},${position.longitude.toStringAsFixed(4)}';
        locationLabel = await LocationService.getLocationAddress(position);
      }

      final crops = await _safeCrops();
      final cropId = crops.isNotEmpty ? crops.first.id : 1;
      final weather = await _safeWeather(locationQuery);
      final soil = await _safeSoil(cropId);
      final tasks = await _safeTasks();
      tasks.sort((a, b) => a.dueDate.compareTo(b.dueDate));

      if (!mounted) return;
      setState(() {
        _locationLabel = locationLabel;
        _weather = weather;
        _soil = soil;
        _crops = crops;
        _tasks = tasks;
        _lastUpdated = DateTime.now();
        _isLoading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  Future<List<Crop>> _safeCrops() async {
    try {
      return await _cropService.getCrops();
    } catch (_) {
      return <Crop>[];
    }
  }

  Future<List<Task>> _safeTasks() async {
    try {
      return await _taskService.getAllTasks();
    } catch (_) {
      return <Task>[];
    }
  }

  Future<Map<String, dynamic>> _safeWeather(String locationQuery) async {
    try {
      return await _soilService.getWeatherPrediction(locationQuery);
    } catch (_) {
      return <String, dynamic>{};
    }
  }

  Future<Map<String, dynamic>> _safeSoil(int cropId) async {
    try {
      return await _soilService.getSoilAnalysis(cropId);
    } catch (_) {
      return <String, dynamic>{};
    }
  }

  double _toDouble(dynamic value, {double fallback = 0.0}) {
    if (value is num) return value.toDouble();
    return double.tryParse(value?.toString() ?? '') ?? fallback;
  }

  String _fmtLastUpdated(DateTime dateTime) {
    final h = dateTime.hour.toString().padLeft(2, '0');
    final m = dateTime.minute.toString().padLeft(2, '0');
    return '$h:$m';
  }

  int get _activeTaskCount => _tasks.where((t) => !t.completed).length;

  Widget _metricTile({
    required IconData icon,
    required String label,
    required String value,
    Color color = const Color(0xFF1B5E20),
  }) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFE0E7D8)),
      ),
      child: Row(
        children: [
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              color: color.withOpacity(0.12),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(icon, color: color, size: 20),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  label,
                  style: const TextStyle(
                    fontSize: 12,
                    color: Color(0xFF6E7B67),
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  value,
                  style: const TextStyle(
                    fontSize: 16,
                    color: Color(0xFF1F2A1C),
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionCard({
    required String title,
    required Widget child,
    Widget? trailing,
  }) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFFE0E7D8)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    color: Color(0xFF1F2A1C),
                  ),
                ),
              ),
              if (trailing != null) trailing,
            ],
          ),
          const SizedBox(height: 12),
          child,
        ],
      ),
    );
  }

  Widget _quickAction({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
  }) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(12),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 12),
        decoration: BoxDecoration(
          color: const Color(0xFFF2F7EC),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, color: const Color(0xFF2E7D32), size: 20),
            const SizedBox(height: 6),
            Text(
              label,
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w600,
                color: Color(0xFF2E3D2A),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final temperature = _toDouble(
      _weather['temperature'] ?? _weather['temp'] ?? _weather['temp_c'],
      fallback: 0.0,
    );
    final humidity = _toDouble(_weather['humidity'], fallback: 0.0);
    final wind = _toDouble(_weather['wind_speed'], fallback: 0.0);
    final rainfall = _toDouble(
      _weather['precipitation'] ?? _weather['rainfall'],
      fallback: 0.0,
    );
    final soilPh = _toDouble(
      _soil['ph_level'] ?? _soil['ph'] ?? _soil['soil_pH'],
      fallback: 0.0,
    );

    return Scaffold(
      backgroundColor: const Color(0xFFF3F6EE),
      floatingActionButton: const AIAssistantFAB(
        pageContext: 'dashboard',
        userId: 'user123',
        userData: {'module': 'dashboard'},
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _refreshDashboard,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 14, 16, 100),
            children: [
              Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(20),
                  gradient: const LinearGradient(
                    colors: [Color(0xFF1B5E20), Color(0xFF43A047)],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                ),
                child: Row(
                  children: [
                    const Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Smart Farm Command Center',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 20,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          SizedBox(height: 6),
                          Text(
                            'Monitor, plan, and manage everything from one dashboard.',
                            style: TextStyle(color: Color(0xFFEAF6E6), fontSize: 13),
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      onPressed: _refreshDashboard,
                      icon: const Icon(Icons.refresh_rounded, color: Colors.white),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              Text(
                'Live Location: $_locationLabel',
                style: const TextStyle(
                  color: Color(0xFF5B6855),
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Last sync: ${_fmtLastUpdated(_lastUpdated)}',
                style: const TextStyle(
                  color: Color(0xFF7B8676),
                  fontSize: 12,
                ),
              ),
              const SizedBox(height: 14),
              if (_isLoading)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 40),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_error != null)
                Container(
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: const Color(0xFFFFF4F2),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: const Color(0xFFF2C9C2)),
                  ),
                  child: Text(
                    'Failed to load dashboard data: $_error',
                    style: const TextStyle(color: Color(0xFF8E2B23)),
                  ),
                )
              else ...[
                GridView.count(
                  crossAxisCount: 2,
                  mainAxisSpacing: 10,
                  crossAxisSpacing: 10,
                  childAspectRatio: 1.35,
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  children: [
                    _metricTile(
                      icon: Icons.thermostat_rounded,
                      label: 'Temperature',
                      value: '${temperature.toStringAsFixed(1)}°C',
                    ),
                    _metricTile(
                      icon: Icons.water_drop_rounded,
                      label: 'Humidity',
                      value: '${humidity.toStringAsFixed(0)}%',
                      color: const Color(0xFF1565C0),
                    ),
                    _metricTile(
                      icon: Icons.grass_rounded,
                      label: 'Crops',
                      value: _crops.length.toString(),
                      color: const Color(0xFF2E7D32),
                    ),
                    _metricTile(
                      icon: Icons.event_note_rounded,
                      label: 'Active Tasks',
                      value: _activeTaskCount.toString(),
                      color: const Color(0xFFEF6C00),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                _sectionCard(
                  title: 'Weather Snapshot',
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              (_weather['condition'] ?? 'Current Conditions').toString(),
                              style: const TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w700,
                                color: Color(0xFF1F2A1C),
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text('Rainfall: ${rainfall.toStringAsFixed(1)} mm'),
                            Text('Wind: ${wind.toStringAsFixed(1)} m/s'),
                          ],
                        ),
                      ),
                      Text(
                        '${temperature.toStringAsFixed(1)}°C',
                        style: const TextStyle(
                          fontSize: 28,
                          fontWeight: FontWeight.w700,
                          color: Color(0xFF2E7D32),
                        ),
                      ),
                    ],
                  ),
                  trailing: TextButton(
                    onPressed: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => const WeatherScreen()),
                      );
                    },
                    child: const Text('Details'),
                  ),
                ),
                const SizedBox(height: 12),
                _sectionCard(
                  title: 'Task Queue',
                  trailing: TextButton(
                    onPressed: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => const TaskCalendarScreen()),
                      );
                    },
                    child: const Text('Manage'),
                  ),
                  child: _tasks.isEmpty
                      ? const Text('No pending tasks found.')
                      : Column(
                          children: _tasks.take(3).map((task) {
                            final due = task.dueDate.toLocal().toString().split(' ').first;
                            return Container(
                              margin: const EdgeInsets.only(bottom: 8),
                              padding: const EdgeInsets.all(10),
                              decoration: BoxDecoration(
                                color: task.completed
                                    ? const Color(0xFFEAF5EA)
                                    : const Color(0xFFFFF7EB),
                                borderRadius: BorderRadius.circular(10),
                              ),
                              child: Row(
                                children: [
                                  Icon(
                                    task.completed
                                        ? Icons.check_circle_rounded
                                        : Icons.pending_actions_rounded,
                                    size: 18,
                                    color: task.completed
                                        ? const Color(0xFF2E7D32)
                                        : const Color(0xFFEF6C00),
                                  ),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: Text(
                                      task.taskType,
                                      style: const TextStyle(fontWeight: FontWeight.w600),
                                    ),
                                  ),
                                  Text(
                                    due,
                                    style: const TextStyle(
                                      color: Color(0xFF5F6A59),
                                      fontSize: 12,
                                    ),
                                  ),
                                ],
                              ),
                            );
                          }).toList(),
                        ),
                ),
                const SizedBox(height: 12),
                _sectionCard(
                  title: 'Crop & Soil Overview',
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _crops.isEmpty
                            ? 'No crops registered yet.'
                            : 'Top crop: ${_crops.first.cropName} (${_crops.first.season})',
                      ),
                      const SizedBox(height: 8),
                      Text('Soil pH: ${soilPh.toStringAsFixed(2)}'),
                      Text(
                        'Moisture: ${_toDouble(_soil['moisture']).toStringAsFixed(1)}%',
                      ),
                      const SizedBox(height: 8),
                      Text(
                        (_soil['recommendations'] ?? 'No soil recommendation available.').toString(),
                        style: const TextStyle(color: Color(0xFF5B6855)),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                _sectionCard(
                  title: 'Unified Controls',
                  child: GridView.count(
                    crossAxisCount: 3,
                    mainAxisSpacing: 10,
                    crossAxisSpacing: 10,
                    childAspectRatio: 1.1,
                    shrinkWrap: true,
                    physics: const NeverScrollableScrollPhysics(),
                    children: [
                      _quickAction(
                        icon: Icons.grass_rounded,
                        label: 'Crops',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const CropListScreen()),
                        ),
                      ),
                      _quickAction(
                        icon: Icons.camera_alt_rounded,
                        label: 'Disease',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const DiseaseDetectionScreen()),
                        ),
                      ),
                      _quickAction(
                        icon: Icons.landscape_rounded,
                        label: 'Soil',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const SoilTestScreen()),
                        ),
                      ),
                      _quickAction(
                        icon: Icons.wb_sunny_rounded,
                        label: 'Weather',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const WeatherScreen()),
                        ),
                      ),
                      _quickAction(
                        icon: Icons.storefront_rounded,
                        label: 'Market',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const MarketScreen()),
                        ),
                      ),
                      _quickAction(
                        icon: Icons.support_agent_rounded,
                        label: 'Call AI',
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const IVRInfoScreen()),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
