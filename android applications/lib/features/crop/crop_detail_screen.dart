import 'package:flutter/material.dart';
import 'package:krishi_app/features/crop/crop_model.dart';
import 'package:krishi_app/features/crop/crop_service.dart';
import 'package:krishi_app/features/task/task_screen.dart';

class CropDetailScreen extends StatelessWidget {
  final Crop crop;
  const CropDetailScreen({super.key, required this.crop});

  @override
  Widget build(BuildContext context) {
    final cropService = CropService();

    void _deleteCrop() {
      cropService.deleteCrop(crop.id).then((_) {
        Navigator.pop(context);
      }).catchError((error) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to delete crop: $error')),
        );
      });
    }

    return Scaffold(
      appBar: AppBar(title: Text(crop.cropName)),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Season: ${crop.season}'),
            Text('Area: ${crop.areaInAcre} acres'),
            Text('Sowing Date: ${crop.sowingDate.toLocal().toString().split(' ')[0]}'),
            Text('Created At: ${crop.createdAt.toLocal().toString().split(' ')[0]}'),
            const SizedBox(height: 20),
            Row(
              children: [
                ElevatedButton(
                  onPressed: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => TaskScreen(cropId: crop.id),
                      ),
                    );
                  },
                  child: const Text('View Tasks'),
                ),
                const SizedBox(width: 10),
                ElevatedButton(
                  onPressed: _deleteCrop,
                  style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
                  child: const Text('Delete'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
