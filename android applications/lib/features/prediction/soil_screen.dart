import 'package:flutter/material.dart';
import 'prediction_service.dart';

class SoilScreen extends StatefulWidget {
  const SoilScreen({super.key});

  @override
  State<SoilScreen> createState() => _SoilScreenState();
}

class _SoilScreenState extends State<SoilScreen> {
  final _cropIdController = TextEditingController();
  final _predictionService = PredictionService();
  Future<Map<String, dynamic>>? _predictionFuture;

  void _getPrediction() {
    if (_cropIdController.text.isNotEmpty) {
      setState(() {
        _predictionFuture = _predictionService.getSoilPrediction(
          int.parse(_cropIdController.text),
        );
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Soil Prediction")),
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
                              'Failed to load soil prediction: ${snapshot.error}',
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
                            Text('Soil Type: ${data['soil_type'] ?? 'N/A'}'),
                            Text('pH Level: ${data['ph_level'] ?? 'N/A'}'),
                            Text('Nitrogen: ${data['nitrogen'] ?? 'N/A'}'),
                            Text('Phosphorus: ${data['phosphorus'] ?? 'N/A'}'),
                            Text('Potassium: ${data['potassium'] ?? 'N/A'}'),
                            Text(
                              'Organic Matter: ${data['organic_matter'] ?? 'N/A'}%',
                            ),
                            Text('Moisture: ${data['moisture'] ?? 'N/A'}%'),
                            if (data['recommendations'] != null)
                              Text(
                                'Recommendations: ${data['recommendations']}',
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
}
