class Crop {
  final int id;
  final String cropName;
  final String season;
  final double areaInAcre;
  final DateTime sowingDate;
  final int farmerId;
  final DateTime createdAt;

  Crop({
    required this.id,
    required this.cropName,
    required this.season,
    required this.areaInAcre,
    required this.sowingDate,
    required this.farmerId,
    required this.createdAt,
  });

  static DateTime? _parseDate(dynamic value) {
    if (value == null) return null;
    if (value is String && value.isNotEmpty) {
      return DateTime.tryParse(value);
    }
    return null;
  }

  static int _toInt(dynamic value, {int fallback = 0}) {
    if (value is int) return value;
    if (value is num) return value.toInt();
    return fallback;
  }

  static double _toDouble(dynamic value, {double fallback = 0.0}) {
    if (value is double) return value;
    if (value is num) return value.toDouble();
    if (value is String) return double.tryParse(value) ?? fallback;
    return fallback;
  }

  factory Crop.fromJson(Map<String, dynamic> json) {
    final createdAt = _parseDate(json['createdAt']) ??
        _parseDate(json['created_at']) ??
        DateTime.now();
    final sowingDate = _parseDate(json['sowingDate']) ??
        _parseDate(json['plantingDate']) ??
        createdAt;

    final dynamic farmerValue = json['farmerId'] ??
        (json['farmer'] is Map<String, dynamic>
            ? (json['farmer'] as Map<String, dynamic>)['id']
            : null);

    return Crop(
      id: _toInt(json['id']),
      cropName: (json['cropName'] ?? json['name'] ?? 'Unknown Crop').toString(),
      season: (json['season'] ?? json['type'] ?? 'General').toString(),
      areaInAcre: _toDouble(json['areaInAcre'] ?? json['area']),
      sowingDate: sowingDate,
      farmerId: _toInt(farmerValue, fallback: 1),
      createdAt: createdAt,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      // Primary keys expected by backend DTO
      'name': cropName,
      'area': areaInAcre,
      'farmerId': farmerId,

      // Compatibility fields for existing app usage
      'id': id,
      'cropName': cropName,
      'season': season,
      'areaInAcre': areaInAcre,
      'sowingDate': sowingDate.toIso8601String(),
    };
  }
}
