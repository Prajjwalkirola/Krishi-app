import 'package:flutter/material.dart';
import '../../core/theme/app_color.dart';
import '../../core/theme/app_text_styles.dart';

class NpkResultCard extends StatelessWidget {
  final String cropName;
  final String recommendation;
  final String nitrogenAdvice;
  final String phosphorusAdvice;
  final String potassiumAdvice;
  final double confidence;

  const NpkResultCard({
    super.key,
    required this.cropName,
    required this.recommendation,
    required this.nitrogenAdvice,
    required this.phosphorusAdvice,
    required this.potassiumAdvice,
    required this.confidence,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.card,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _header(),
          const SizedBox(height: 16),

          _recommendationSection(),
          const SizedBox(height: 16),

          _npkRow(),
          const SizedBox(height: 16),

          _confidenceIndicator(),
        ],
      ),
    );
  }

  /// 🔰 HEADER
  Widget _header() {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: AppColors.primary.withOpacity(0.1),
            borderRadius: BorderRadius.circular(12),
          ),
          child: const Icon(
            Icons.science,
            color: AppColors.primary,
          ),
        ),
        const SizedBox(width: 12),
        Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              "$cropName Fertilizer Advisory",
              style: AppTextStyles.cardTitle,
            ),
            const SizedBox(height: 4),
            const Text(
              "NPK Recommendation",
              style: AppTextStyles.small,
            ),
          ],
        ),
      ],
    );
  }

  /// 📌 MAIN RECOMMENDATION
  Widget _recommendationSection() {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.background,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        recommendation,
        style: const TextStyle(
          fontSize: 14,
          height: 1.4,
        ),
      ),
    );
  }

  /// 🧪 NPK DETAILS
  Widget _npkRow() {
    return Row(
      children: [
        Expanded(
          child: _nutrientCard(
            label: "Nitrogen (N)",
            description: nitrogenAdvice,
            color: AppColors.success,
            icon: Icons.eco,
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: _nutrientCard(
            label: "Phosphorus (P)",
            description: phosphorusAdvice,
            color: AppColors.warning,
            icon: Icons.grain,
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: _nutrientCard(
            label: "Potassium (K)",
            description: potassiumAdvice,
            color: AppColors.primary,
            icon: Icons.bubble_chart,
          ),
        ),
      ],
    );
  }

  Widget _nutrientCard({
    required String label,
    required String description,
    required Color color,
    required IconData icon,
  }) {
    return Container(
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: color.withOpacity(0.08),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 20, color: color),
          const SizedBox(height: 6),
          Text(
            label,
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w600,
              color: color,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            description,
            maxLines: 3,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontSize: 11),
          ),
        ],
      ),
    );
  }

  /// 📊 CONFIDENCE BAR
  Widget _confidenceIndicator() {
    final percent = (confidence * 100).clamp(0, 100).toInt();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          "Prediction Confidence: $percent%",
          style: AppTextStyles.small,
        ),
        const SizedBox(height: 6),
        ClipRRect(
          borderRadius: BorderRadius.circular(10),
          child: LinearProgressIndicator(
            value: confidence,
            minHeight: 8,
            backgroundColor: Colors.grey.shade200,
            color: confidence > 0.75
                ? AppColors.success
                : AppColors.warning,
          ),
        ),
      ],
    );
  }
}
