import 'package:flutter/material.dart';
import 'prediction_service.dart';

class YieldScreen extends StatefulWidget {
  const YieldScreen({super.key});

  @override
  State<YieldScreen> createState() => _YieldScreenState();
}

class _YieldScreenState extends State<YieldScreen> {
  final _cropIdController = TextEditingController();
  final _predictionService = PredictionService();
  Future<Map<String, dynamic>>? _predictionFuture;

  void _getPrediction() {
    if (_cropIdController.text.isNotEmpty) {
      setState(() {
        _predictionFuture = _predictionService.getYieldPrediction(
          int.parse(_cropIdController.text),
        );
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Yield Prediction")),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            TextField(
              controller: _cropIdController,
              decoration: const InputDecoration(
                labelText: 'Enter Crop ID',
                border: OutlineInputBorder(),
              ),
              keyboardType: TextInputType.number,
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _getPrediction,
              child: const Text('Get Prediction'),
            ),
            const SizedBox(height: 16),
            if (_predictionFuture != null)
              Expanded(
                child: FutureBuilder<Map<String, dynamic>>(
                  future: _predictionFuture,
                  builder: (context, snapshot) {
                    if (snapshot.connectionState == ConnectionState.waiting) {
                      return const Center(child: CircularProgressIndicator());
                    } else if (snapshot.hasError) {
                      return Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(
                              Icons.error,
                              size: 48,
                              color: Colors.red,
                            ),
                            const SizedBox(height: 16),
                            Text(
                              'Failed to load yield prediction: ${snapshot.error}',
                              textAlign: TextAlign.center,
                              style: const TextStyle(color: Colors.red),
                            ),
                            const SizedBox(height: 16),
                            ElevatedButton(
                              onPressed: _getPrediction,
                              child: const Text('Retry'),
                            ),
                          ],
                        ),
                      );
                    } else if (snapshot.hasData) {
                      final data = snapshot.data!;
                      return SingleChildScrollView(
                        padding: const EdgeInsets.all(16.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Predicted Yield: ${data['predicted_yield'] ?? 'N/A'} ${data['unit'] ?? ''}',
                            ),
                            if (data['factors'] != null &&
                                data['factors'] is Map)
                              ..._buildFactorsList(data['factors']),
                            if (data['recommendations'] != null)
                              Text(
                                'Recommendations: ${data['recommendations']}',
                              ),
                            if (data['confidence'] != null)
                              Text(
                                'Confidence: ${(data['confidence'] * 100).round()}%',
                              ),
                          ],
                        ),
                      );
                    } else {
                      return const Center(
                        child: Text('Enter a crop ID to get a prediction.'),
                      );
                    }
                  },
                ),
              ),
          ],
        ),
      ),
    );
  }

  List<Widget> _buildFactorsList(Map<String, dynamic> factors) {
    return factors.entries.map((entry) {
      return Text('${entry.key}: ${(entry.value * 100).round()}%');
    }).toList();
  }
}
