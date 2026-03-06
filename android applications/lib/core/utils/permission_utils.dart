import 'package:permission_handler/permission_handler.dart';

class PermissionUtils {
  PermissionUtils._(); // prevent instantiation

  /* ================= LOCATION ================= */

  static Future<bool> location() async {
    final status = await Permission.location.request();
    return status.isGranted;
  }

  /* ================= CAMERA ================= */

  static Future<bool> camera() async {
    final status = await Permission.camera.request();
    return status.isGranted;
  }

  /* ================= MICROPHONE (IVR / CALLS) ================= */

  static Future<bool> microphone() async {
    final status = await Permission.microphone.request();
    return status.isGranted;
  }

  /* ================= STORAGE ================= */

  static Future<bool> storage() async {
    final status = await Permission.storage.request();
    return status.isGranted;
  }

  /* ================= MULTIPLE PERMISSIONS ================= */

  /// For camera + location + mic (crop health, AI, IVR)
  static Future<bool> requestAllCritical() async {
    final statuses = await [
      Permission.location,
      Permission.camera,
      Permission.microphone,
      Permission.storage,
    ].request();

    return statuses.values.every((status) => status.isGranted);
  }

  /* ================= CHECK ONLY ================= */

  static Future<bool> isLocationGranted() async =>
      Permission.location.isGranted;

  static Future<bool> isCameraGranted() async =>
      Permission.camera.isGranted;

  static Future<bool> isMicGranted() async =>
      Permission.microphone.isGranted;

  /* ================= SETTINGS ================= */

  /// Open app settings if permission permanently denied
  static Future<void> openSettingsIfPermanentlyDenied(
      Permission permission) async {
    if (await permission.isPermanentlyDenied) {
      await openAppSettings();
    }
  }
}