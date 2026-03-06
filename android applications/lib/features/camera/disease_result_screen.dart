import 'package:flutter/material.dart';
import 'dart:io';

class DiseaseResultScreen extends StatelessWidget {
  final Map<String, dynamic> diseaseResult;
  final File? originalImage;

  const DiseaseResultScreen({
    super.key,
    required this.diseaseResult,
    this.originalImage,
  });

  @override
  Widget build(BuildContext context) {
    final diseaseData = diseaseResult['data'] ?? diseaseResult;
    final diseaseName = diseaseData['disease_name'] ?? 'Unknown Disease';
    final confidence = (diseaseData['confidence'] ?? 0).toStringAsFixed(2);
    final severity = diseaseData['severity'] ?? 'Unknown';
    final analysisStatus =
        (diseaseData['analysis_status'] ?? 'ok').toString().toLowerCase();
    final rejectionReason = (diseaseData['rejection_reason'] ?? '').toString();
    final isRejected = analysisStatus == 'rejected' ||
        analysisStatus == 'low_confidence' ||
        analysisStatus == 'model_unavailable';
    final isHealthy = diseaseName.toString().toLowerCase() == 'healthy';
    final treatments = diseaseData['treatment_recommendations'] ?? [];
    final preventiveMeasures = diseaseData['preventive_measures'] ?? [];
    final affectedArea = diseaseData['affected_area_percentage'] ?? 0;
    final aiAdvice = diseaseData['ai_advice'] ?? 'No additional advice available';

    return Scaffold(
      appBar: AppBar(
        title: const Text('Disease Detection Results'),
        backgroundColor: Colors.green[700],
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Original Image
            if (originalImage != null)
              Container(
                width: double.infinity,
                height: 250,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.grey[300]!, width: 1),
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Image.file(
                    originalImage!,
                    fit: BoxFit.cover,
                  ),
                ),
              ),
            const SizedBox(height: 20),

            // Disease Detection Card
            Card(
              elevation: 4,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isHealthy
                          ? 'Healthy Crop Detected'
                          : (isRejected ? 'Image Quality Check' : 'Disease Detected'),
                      style: Theme.of(context).textTheme.titleSmall?.copyWith(
                            color: Colors.grey[600],
                          ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      diseaseName,
                      style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: isHealthy
                                ? Colors.green[700]
                                : (isRejected ? Colors.amber[800] : Colors.red[700]),
                          ),
                    ),
                    if (isRejected && rejectionReason.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Text(
                        rejectionReason,
                        style: TextStyle(color: Colors.grey[700]),
                      ),
                    ],
                    const SizedBox(height: 16),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        _buildStatTile(
                          context,
                          'Confidence',
                          '$confidence%',
                          Colors.blue,
                        ),
                        _buildStatTile(
                          context,
                          'Severity',
                          severity,
                          isHealthy ? Colors.green : _getSeverityColor(severity),
                        ),
                        _buildStatTile(
                          context,
                          'Affected Area',
                          '${affectedArea.toStringAsFixed(1)}%',
                          Colors.orange,
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),

            // Treatment Recommendations
            if (!isRejected) ...[
              _buildSectionCard(
                context,
                'Treatment Recommendations',
                treatments,
                Icons.healing,
                Colors.green,
              ),
              const SizedBox(height: 16),

              // Preventive Measures
              _buildSectionCard(
                context,
                'Preventive Measures',
                preventiveMeasures,
                Icons.shield,
                Colors.blue,
              ),
              const SizedBox(height: 16),
            ],

            // AI Advice
            Card(
              elevation: 2,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.auto_awesome, color: Colors.amber[700]),
                        const SizedBox(width: 8),
                        Text(
                          'AI Advisor Recommendation',
                          style:
                              Theme.of(context).textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Text(
                      aiAdvice is String ? aiAdvice : aiAdvice.toString(),
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                            height: 1.5,
                          ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),

            // Action Buttons
            SizedBox(
              width: double.infinity,
              child: Column(
                children: [
                  ElevatedButton.icon(
                    onPressed: () {
                      Navigator.pop(context);
                    },
                    icon: const Icon(Icons.arrow_back),
                    label: const Text('Take Another Photo'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.green[700],
                      padding: const EdgeInsets.symmetric(vertical: 12),
                    ),
                  ),
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    onPressed: () {
                      // Share results
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text('Results shared successfully'),
                        ),
                      );
                    },
                    icon: const Icon(Icons.share),
                    label: const Text('Share Results'),
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }

  Widget _buildStatTile(
    BuildContext context,
    String label,
    String value,
    Color color,
  ) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(8),
        decoration: BoxDecoration(
          color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(8),
        ),
        child: Column(
          children: [
            Text(
              label,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Colors.grey[600],
                  ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 4),
            Text(
              value,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: color,
                  ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSectionCard(
    BuildContext context,
    String title,
    List<dynamic> items,
    IconData icon,
    Color color,
  ) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: color),
                const SizedBox(width: 8),
                Text(
                  title,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            if (items.isEmpty)
              Text(
                'No information available',
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: Colors.grey[600],
                    ),
              )
            else
              Column(
                children: items.map<Widget>((item) {
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 6),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Container(
                          margin: const EdgeInsets.only(top: 6),
                          width: 6,
                          height: 6,
                          decoration: BoxDecoration(
                            color: color,
                            shape: BoxShape.circle,
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            item is String ? item : item.toString(),
                            style: Theme.of(context).textTheme.bodyMedium,
                          ),
                        ),
                      ],
                    ),
                  );
                }).toList(),
              ),
          ],
        ),
      ),
    );
  }

  Color _getSeverityColor(String severity) {
    switch (severity.toLowerCase()) {
      case 'high':
        return Colors.red;
      case 'medium':
        return Colors.orange;
      case 'low':
        return Colors.yellow;
      default:
        return Colors.grey;
    }
  }
}
