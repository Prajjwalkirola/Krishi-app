import '../network/network_config.dart';

class ApiEndpoints {
  ApiEndpoints._();

  static String get backendBase => NetworkConfig.backendBase;
  static String get backendApiBase => NetworkConfig.backendApiBase;
  static String get mlBase => NetworkConfig.mlBase;

  static String get login => '$backendBase/auth/login';
  static String get signup => '$backendBase/auth/signup';
  static String get googleAuth => '$backendBase/auth/google';

  static String get weatherPrediction => '$backendApiBase/predictions/weather';
  static String get weatherAdvisory => '$mlBase/weather/advisory';
  static String get soilPrediction => '$backendApiBase/predictions/soil';
  static String get soilAdvisory => '$mlBase/soil/advisory';
  static String get yieldPrediction => '$backendApiBase/predictions/yield';
  static String get yieldAdvisory => '$mlBase/yield/advisory';

  static String get cropHealthPredict => '$mlBase/disease/detect';
  static String get cropHealthAdvisory => '$mlBase/crop/health/advisory';

  static String get dashboardSummary => '$backendApiBase/dashboard';
  static String get ivrCall => '$backendApiBase/ivr/call';
  static String get voiceCommand => '$backendApiBase/voice/command';
  static String get fertilizerAdvisory => '$mlBase/fertilizer/advisory';
}
