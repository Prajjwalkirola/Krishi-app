import 'package:flutter/material.dart';

class PredictionResultCard extends StatelessWidget {
  final String title;
  final String result;
  final double confidence;

  const PredictionResultCard({
    super.key,
    required this.title,
    required this.result,
    required this.confidence,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Text(result),
            const SizedBox(height: 12),
            LinearProgressIndicator(value: confidence.clamp(0, 1)),
          ],
        ),
      ),
    );
  }
}
