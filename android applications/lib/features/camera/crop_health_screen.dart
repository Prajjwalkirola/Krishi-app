import 'dart:io';
import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:image_picker/image_picker.dart';
import 'package:krishi_app/features/camera/disease_detection_service.dart';
import 'package:krishi_app/features/camera/image_picker_service.dart';

class CropHealthScreen extends StatefulWidget {
  const CropHealthScreen({super.key});

  @override
  State<CropHealthScreen> createState() => _CropHealthScreenState();
}

class _CropHealthScreenState extends State<CropHealthScreen> {
  final _imagePickerService = ImagePickerService();
  final _diseaseDetectionService = DiseaseDetectionService();

  XFile? _image;
  bool _isLoading = false;
  String? _errorMessage;
  Map<String, dynamic>? _detectionResult;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Crop Health')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            ElevatedButton(
              onPressed: _captureImage,
              child: const Text('Take a Picture'),
            ),
            if (_image != null) ...[
              const SizedBox(height: 20),
              Image.file(File(_image!.path), height: 200),
              const SizedBox(height: 20),
              ElevatedButton(
                onPressed: _analyzeImage,
                child: const Text('Analyze'),
              ),
            ],
            if (_isLoading) const CircularProgressIndicator(),
            if (_errorMessage != null) Text(_errorMessage!),
            if (_detectionResult != null) _buildResultsCard(),
          ],
        ),
      ),
    );
  }

  Future<void> _captureImage() async {
    final image = await _imagePickerService.pickImageFromCamera();
    setState(() {
      _image = image;
    });
  }

  Future<void> _analyzeImage() async {
    if (_image == null) return;

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _detectionResult = null;
    });

    try {
      final position = await _determinePosition();
      final result = await _diseaseDetectionService.detectDisease(
        File(_image!.path),
        position.latitude,
        position.longitude,
      );
      setState(() {
        _detectionResult = result;
      });
    } catch (e) {
      setState(() {
        _errorMessage = e.toString();
      });
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  Widget _buildResultsCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Text(_detectionResult.toString()),
      ),
    );
  }

  Future<Position> _determinePosition() async {
    bool serviceEnabled;
    LocationPermission permission;

    serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) {
      return Future.error('Location services are disabled.');
    }

    permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied) {
        return Future.error('Location permissions are denied');
      }
    }

    if (permission == LocationPermission.deniedForever) {
      return Future.error(
          'Location permissions are permanently denied, we cannot request permissions.');
    }

    return await Geolocator.getCurrentPosition();
  }
}
