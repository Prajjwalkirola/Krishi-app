import 'package:geolocator/geolocator.dart';
import 'package:geocoding/geocoding.dart';

class LocationUtils {
  LocationUtils._(); // no object creation

  /* ================= PERMISSION ================= */

  /// Check & request location permission
  static Future<bool> ensurePermission() async {
    bool serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) return false;

    LocationPermission permission = await Geolocator.checkPermission();

    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
    }

    return permission == LocationPermission.always ||
        permission == LocationPermission.whileInUse;
  }

  /* ================= CURRENT LOCATION ================= */

  /// Get current GPS position
  static Future<Position?> getCurrentPosition() async {
    final hasPermission = await ensurePermission();
    if (!hasPermission) return null;

    return await Geolocator.getCurrentPosition(
      desiredAccuracy: LocationAccuracy.high,
    );
  }

  /* ================= ADDRESS ================= */

  /// Convert coordinates → address
  static Future<Placemark?> getAddressFromLatLng(
      double lat, double lng) async {
    try {
      final placemarks = await placemarkFromCoordinates(lat, lng);
      return placemarks.isNotEmpty ? placemarks.first : null;
    } catch (_) {
      return null;
    }
  }

  /// Get readable location string
  static Future<String> getReadableLocation() async {
    final position = await getCurrentPosition();
    if (position == null) return "Location unavailable";

    final placemark = await getAddressFromLatLng(
      position.latitude,
      position.longitude,
    );

    if (placemark == null) return "Unknown location";

    return [
      placemark.locality,
      placemark.administrativeArea,
      placemark.country,
    ].where((e) => e != null && e.isNotEmpty).join(", ");
  }

  /* ================= REGION HELPERS ================= */

  /// Extract state (used for soil + mandi logic)
  static Future<String?> getState() async {
    final pos = await getCurrentPosition();
    if (pos == null) return null;

    final place =
    await getAddressFromLatLng(pos.latitude, pos.longitude);

    return place?.administrativeArea;
  }

  /// Extract district / city
  static Future<String?> getDistrict() async {
    final pos = await getCurrentPosition();
    if (pos == null) return null;

    final place =
    await getAddressFromLatLng(pos.latitude, pos.longitude);

    return place?.locality ?? place?.subAdministrativeArea;
  }

  /* ================= API PAYLOAD ================= */

  /// Payload for backend ML APIs
  static Future<Map<String, dynamic>?> locationPayload() async {
    final pos = await getCurrentPosition();
    if (pos == null) return null;

    final place =
    await getAddressFromLatLng(pos.latitude, pos.longitude);

    return {
      "latitude": pos.latitude,
      "longitude": pos.longitude,
      "state": place?.administrativeArea,
      "district": place?.locality,
      "country": place?.country,
    };
  }

  /* ================= DISTANCE ================= */

  /// Distance between two locations (km)
  static double distanceInKm(
      double lat1,
      double lon1,
      double lat2,
      double lon2,
      ) {
    return Geolocator.distanceBetween(
      lat1,
      lon1,
      lat2,
      lon2,
    ) /
        1000;
  }
}