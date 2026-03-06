import 'package:flutter/material.dart';
import 'package:krishi_app/features/crop/crop_service.dart';
import 'package:krishi_app/features/crop/add_crop_screen.dart';
import 'package:krishi_app/features/crop/crop_detail_screen.dart';
import 'package:krishi_app/features/crop/crop_model.dart';

class CropListScreen extends StatefulWidget {
  const CropListScreen({super.key});

  @override
  State<CropListScreen> createState() => _CropListScreenState();
}

class _CropListScreenState extends State<CropListScreen> {
  final _cropService = CropService();
  late Future<List<Crop>> _cropsFuture;

  @override
  void initState() {
    super.initState();
    _cropsFuture = _cropService.getCrops();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("My Crops")),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const AddCropScreen()),
          ).then((_) {
            setState(() {
              _cropsFuture = _cropService.getCrops();
            });
          });
        },
        child: const Icon(Icons.add),
      ),
      body: FutureBuilder<List<Crop>>(
        future: _cropsFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          } else if (snapshot.hasError) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error, size: 48, color: Colors.red),
                  const SizedBox(height: 16),
                  Text(
                    'Failed to load crops: ${snapshot.error}',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: Colors.red),
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () {
                      setState(() {
                        _cropsFuture = _cropService.getCrops();
                      });
                    },
                    child: const Text('Retry'),
                  ),
                ],
              ),
            );
          } else if (snapshot.hasData) {
            final crops = snapshot.data!;
            if (crops.isEmpty) {
              return const Center(child: Text('No crops found.'));
            }
            return ListView.builder(
              itemCount: crops.length,
              itemBuilder: (context, index) {
                final crop = crops[index];
                return ListTile(
                  title: Text(crop.cropName),
                  subtitle: Text(crop.season),
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => CropDetailScreen(crop: crop),
                      ),
                    );
                  },
                );
              },
            );
          } else {
            return const Center(child: Text('No crops found.'));
          }
        },
      ),
    );
  }
}
