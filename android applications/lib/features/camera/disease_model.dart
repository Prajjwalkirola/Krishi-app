class DiseaseModel {
  final String diseaseName;
  final double confidence;
  final List<String> remedies;

  const DiseaseModel({
    required this.diseaseName,
    required this.confidence,
    this.remedies = const [],
  });

  factory DiseaseModel.fromJson(Map<String, dynamic> json) {
    return DiseaseModel(
      diseaseName: (json['disease_name'] ?? 'Unknown').toString(),
      confidence: (json['confidence'] ?? 0).toDouble(),
      remedies: (json['remedies'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
    );
  }
}
