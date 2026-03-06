import 'package:flutter/material.dart';
import 'dart:io';
import 'package:image_picker/image_picker.dart';
import 'package:krishi_app/features/camera/disease_detection_service.dart';
import 'package:krishi_app/features/camera/disease_result_screen.dart';
import 'package:geolocator/geolocator.dart';
import 'dart:developer' as developer;

class CameraPreviewScreen extends StatefulWidget {
  final CropData? cropData;

  const CameraPreviewScreen({
    super.key,
    this.cropData,
  });

  @override
  State<CameraPreviewScreen> createState() => _CameraPreviewScreenState();
}

class CropData {
  final String cropName;
  final String cropId;
  final double latitude;
  final double longitude;

  CropData({
    required this.cropName,
    required this.cropId,
    required this.latitude,
    required this.longitude,
  });
}

class _CameraPreviewScreenState extends State<CameraPreviewScreen> {
  File? _selectedImage;
  bool _isAnalyzing = false;
  late DiseaseDetectionService _diseaseDetectionService;
  late ImagePicker _imagePicker;

  @override
  void initState() {
    super.initState();
    _diseaseDetectionService = DiseaseDetectionService();
    _imagePicker = ImagePicker();
    _requestLocationPermission();
  }

  Future<void> _requestLocationPermission() async {
    try {
      final permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        await Geolocator.requestPermission();
      }
      developer.log(
        'Location permission status: $permission',
        name: 'CameraPreviewScreen',
      );
    } catch (e) {
      developer.log(
        'Error requesting location permission: $e',
        name: 'CameraPreviewScreen',
        error: e,
      );
    }
  }

  Future<void> _pickImageFromCamera() async {
    try {
      developer.log('Picking image from camera...', name: 'CameraPreviewScreen');
      final pickedFile = await _imagePicker.pickImage(
        source: ImageSource.camera,
        imageQuality: 85,
      );

      if (pickedFile != null) {
        setState(() {
          _selectedImage = File(pickedFile.path);
        });
        developer.log(
          'Image captured from camera: ${pickedFile.path}',
          name: 'CameraPreviewScreen',
        );
      }
    } catch (e) {
      developer.log(
        'Error picking image from camera: $e',
        name: 'CameraPreviewScreen',
        error: e,
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error accessing camera: $e')),
        );
      }
    }
  }

  Future<void> _pickImageFromGallery() async {
    try {
      developer.log('Picking image from gallery...', name: 'CameraPreviewScreen');
      final pickedFile = await _imagePicker.pickImage(
        source: ImageSource.gallery,
        imageQuality: 85,
      );

      if (pickedFile != null) {
        setState(() {
          _selectedImage = File(pickedFile.path);
        });
        developer.log(
          'Image selected from gallery: ${pickedFile.path}',
          name: 'CameraPreviewScreen',
        );
      }
    } catch (e) {
      developer.log(
        'Error picking image from gallery: $e',
        name: 'CameraPreviewScreen',
        error: e,
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error accessing gallery: $e')),
        );
      }
    }
  }

  Future<void> _analyzeImage() async {
    if (_selectedImage == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select an image first')),
      );
      return;
    }

    setState(() {
      _isAnalyzing = true;
    });

    try {
      developer.log(
        'Starting disease analysis for image: ${_selectedImage!.path}',
        name: 'CameraPreviewScreen',
      );

      // Get current location
      Position? position;
      try {
        position = await Geolocator.getCurrentPosition();
      } catch (e) {
        developer.log(
          'Error getting location: $e',
          name: 'CameraPreviewScreen',
          error: e,
        );
      }

      final latitude = position?.latitude ?? 0.0;
      final longitude = position?.longitude ?? 0.0;

      developer.log(
        'Location obtained: $latitude, $longitude',
        name: 'CameraPreviewScreen',
      );

      // Call disease detection service
      final result =
          await _diseaseDetectionService.detectDisease(
        _selectedImage!,
        latitude,
        longitude,
        cropType: widget.cropData?.cropName,
        cropId: widget.cropData?.cropId,
      );

      developer.log(
        'Disease detection result received',
        name: 'CameraPreviewScreen',
      );

      if (mounted) {
        // Navigate to result screen
        Navigator.of(context).push(
          MaterialPageRoute(
            builder: (context) => DiseaseResultScreen(
              diseaseResult: result,
              originalImage: _selectedImage,
            ),
          ),
        );
      }
    } catch (e) {
      developer.log(
        'Error analyzing image: $e',
        name: 'CameraPreviewScreen',
        error: e,
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error analyzing image: $e'),
            duration: const Duration(seconds: 4),
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() {
          _isAnalyzing = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Disease Detection'),
        backgroundColor: Colors.green[700],
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Crop Information (if available)
            if (widget.cropData != null)
              Card(
                elevation: 2,
                child: Padding(
                  padding: const EdgeInsets.all(12.0),
                  child: Row(
                    children: [
                      Icon(Icons.agriculture, color: Colors.green[700]),
                      const SizedBox(width: 12),
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Analyzing Crop:',
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                          Text(
                            widget.cropData!.cropName,
                            style:
                                Theme.of(context).textTheme.titleMedium?.copyWith(
                                      fontWeight: FontWeight.bold,
                                    ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            if (widget.cropData != null) const SizedBox(height: 20),

            // Image Preview Card
            Card(
              elevation: 4,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              child: Container(
                width: double.infinity,
                height: 300,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(12),
                  color: Colors.grey[200],
                ),
                child: _selectedImage != null
                    ? ClipRRect(
                        borderRadius: BorderRadius.circular(12),
                        child: Image.file(
                          _selectedImage!,
                          fit: BoxFit.cover,
                        ),
                      )
                    : Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(
                            Icons.image_not_supported,
                            size: 80,
                            color: Colors.grey[400],
                          ),
                          const SizedBox(height: 16),
                          Text(
                            'No image selected',
                            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                  color: Colors.grey[600],
                                ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            'Take or pick a photo to analyze',
                            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                  color: Colors.grey[500],
                                ),
                          ),
                        ],
                      ),
              ),
            ),
            const SizedBox(height: 24),

            // Action Buttons
            Row(
              children: [
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: _pickImageFromCamera,
                    icon: const Icon(Icons.camera_alt),
                    label: const Text('Take Photo'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.blue,
                      padding: const EdgeInsets.symmetric(vertical: 12),
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _pickImageFromGallery,
                    icon: const Icon(Icons.image),
                    label: const Text('Pick Image'),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),

            // Analyze Button
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: _isAnalyzing ? null : _analyzeImage,
                icon: _isAnalyzing
                    ? SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          valueColor: AlwaysStoppedAnimation<Color>(
                            Colors.white.withOpacity(0.7),
                          ),
                        ),
                      )
                    : const Icon(Icons.search),
                label: Text(
                  _isAnalyzing ? 'Analyzing...' : 'Analyze for Disease',
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.green[700],
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  disabledBackgroundColor: Colors.grey[400],
                ),
              ),
            ),
            const SizedBox(height: 24),

            // Tips & Guidelines
            Card(
              elevation: 2,
              color: Colors.blue[50],
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.lightbulb, color: Colors.blue[700]),
                        const SizedBox(width: 8),
                        Text(
                          'Tips for Better Analysis',
                          style:
                              Theme.of(context).textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    _buildTip(context, 'Good lighting: Capture the affected area in natural light'),
                    _buildTip(context, 'Zoom in: Focus on the affected leaves or parts'),
                    _buildTip(context, 'Clear photo: Ensure the image is not blurry'),
                    _buildTip(context, 'Multiple angles: Take photos from different angles if possible'),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTip(BuildContext context, String text) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Padding(
            padding: EdgeInsets.only(top: 4),
            child: Icon(Icons.check_circle_outline, size: 18, color: Colors.green),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              text,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ),
        ],
      ),
    );
  }
}
