import 'package:geolocator/geolocator.dart';
import 'package:permission_handler/permission_handler.dart';
import '../network/api_client.dart';

class LocationService {
  static Future<bool> requestLocationPermission() async {
    var status = await Permission.location.status;
    if (status.isDenied) {
      status = await Permission.location.request();
    }
    return status.isGranted;
  }

  static Future<Position?> getCurrentLocation() async {
    try {
      bool hasPermission = await requestLocationPermission();
      if (!hasPermission) {
        return null;
      }

      return await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
      );
    } catch (e) {
      print('Error getting location: $e');
      return null;
    }
  }

  /// Reverse geocode via Nominatim (FREE) - converts lat/lon to address.
  static Future<String> getLocationAddress(Position position) async {
    try {
      final data = await ApiClient.mlGet(
        '/geocode/reverse?lat=${position.latitude}&lon=${position.longitude}',
      );
      return data['address'] ??
          '${position.latitude.toStringAsFixed(2)}, ${position.longitude.toStringAsFixed(2)}';
    } catch (_) {}
    return '${position.latitude.toStringAsFixed(2)}, ${position.longitude.toStringAsFixed(2)}';
  }

  static Stream<Position> getLocationStream() {
    return Geolocator.getPositionStream(
      locationSettings: const LocationSettings(
        accuracy: LocationAccuracy.high,
        distanceFilter: 10, // Update every 10 meters
      ),
    );
  }
}
