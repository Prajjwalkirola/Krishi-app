import 'dart:io';

class NetworkConfig {
  NetworkConfig._();

  static const String _apiHostDefine = String.fromEnvironment(
    'API_HOST',
    defaultValue: '',
  );
  static const String _apiPortDefine = String.fromEnvironment(
    'API_PORT',
    defaultValue: '8081',
  );
  static const String _mlPortDefine = String.fromEnvironment(
    'ML_PORT',
    defaultValue: '8000',
  );
  static const bool _useAdbReverse = bool.fromEnvironment(
    'USE_ADB_REVERSE',
    defaultValue: false,
  );

  static String get _apiPort =>
      _apiPortDefine.trim().isEmpty ? '8081' : _apiPortDefine.trim();
  static String get _mlPort =>
      _mlPortDefine.trim().isEmpty ? '8000' : _mlPortDefine.trim();

  static List<String> get backendBaseCandidates {
    final candidates = <String>[];
    final hostFromDefine = _apiHostDefine.trim();
    if (hostFromDefine.isNotEmpty) {
      candidates.add('http://$hostFromDefine:$_apiPort');
    }

    if (Platform.isAndroid) {
      if (_useAdbReverse) {
        candidates.add('http://127.0.0.1:$_apiPort');
      }
      candidates.add('http://10.0.2.2:$_apiPort');
      candidates.add('http://127.0.0.1:$_apiPort');
    } else {
      candidates.add('http://127.0.0.1:$_apiPort');
      candidates.add('http://localhost:$_apiPort');
    }

    return _dedupe(candidates);
  }

  static List<String> get backendApiBaseCandidates =>
      backendBaseCandidates.map((base) => '$base/api').toList(growable: false);

  static List<String> get mlBaseCandidates {
    final candidates = <String>[];
    final hostFromDefine = _apiHostDefine.trim();
    if (hostFromDefine.isNotEmpty) {
      candidates.add('http://$hostFromDefine:$_mlPort');
    }

    if (Platform.isAndroid) {
      if (_useAdbReverse) {
        candidates.add('http://127.0.0.1:$_mlPort');
      }
      candidates.add('http://10.0.2.2:$_mlPort');
      candidates.add('http://127.0.0.1:$_mlPort');
    } else {
      candidates.add('http://127.0.0.1:$_mlPort');
      candidates.add('http://localhost:$_mlPort');
    }

    return _dedupe(candidates);
  }

  static String get backendBase => backendBaseCandidates.first;
  static String get backendApiBase => backendApiBaseCandidates.first;
  static String get mlBase => mlBaseCandidates.first;

  static List<String> _dedupe(List<String> input) {
    final seen = <String>{};
    final out = <String>[];
    for (final value in input) {
      if (seen.add(value)) {
        out.add(value);
      }
    }
    return out;
  }
}
