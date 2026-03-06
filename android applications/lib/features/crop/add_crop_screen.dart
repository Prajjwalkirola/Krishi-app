import 'package:flutter/material.dart';
import 'package:krishi_app/features/crop/crop_model.dart';
import 'package:krishi_app/features/crop/crop_service.dart';
import 'package:krishi_app/widgets/primary_button.dart';
import 'package:krishi_app/widgets/text_input.dart';
import 'package:intl/intl.dart';

class AddCropScreen extends StatefulWidget {
  const AddCropScreen({super.key});

  @override
  State<AddCropScreen> createState() => _AddCropScreenState();
}

class _AddCropScreenState extends State<AddCropScreen> {
  final _cropNameController = TextEditingController();
  final _areaController = TextEditingController();
  bool _isSubmitting = false;

  // Season dropdown
  String? _selectedSeason;
  final List<String> _seasons = ['Kharif', 'Rabi', 'Zaid'];

  // Sowing date
  DateTime? _selectedSowingDate;

  final _cropService = CropService();

  Future<void> _saveCrop() async {
    if (_isSubmitting) return;

    // Validate inputs
    final cropName = _cropNameController.text.trim();
    if (cropName.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter crop name')),
      );
      return;
    }
    if (_selectedSeason == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select a season')),
      );
      return;
    }
    final areaValue = double.tryParse(_areaController.text.trim());
    if (areaValue == null || areaValue <= 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter a valid area')),
      );
      return;
    }
    if (_selectedSowingDate == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select sowing date')),
      );
      return;
    }

    final crop = Crop(
      id: 0, // The backend will assign the id
      cropName: cropName,
      season: _selectedSeason!,
      areaInAcre: areaValue,
      sowingDate: _selectedSowingDate!,
      farmerId: 1, // Replace with the actual farmer ID
      createdAt: DateTime.now(),
    );

    setState(() {
      _isSubmitting = true;
    });

    try {
      await _cropService.addCrop(crop);
      if (!mounted) return;
      Navigator.pop(context);
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Failed to add crop: $error')),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isSubmitting = false;
        });
      }
    }
  }

  Future<void> _selectSowingDate() async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: _selectedSowingDate ?? DateTime.now(),
      firstDate: DateTime(2020),
      lastDate: DateTime(2030),
      builder: (context, child) {
        return Theme(
          data: Theme.of(context).copyWith(
            colorScheme: const ColorScheme.light(
              primary: Color(0xFF2E7D32), // Green primary color
              onPrimary: Colors.white,
              onSurface: Colors.black,
            ),
          ),
          child: child!,
        );
      },
    );
    if (picked != null && picked != _selectedSowingDate) {
      setState(() {
        _selectedSowingDate = picked;
      });
    }
  }

  @override
  void dispose() {
    _cropNameController.dispose();
    _areaController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Add Crop"),
        backgroundColor: const Color(0xFF2E7D32),
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Crop Name
            TextInput(label: "Crop Name", controller: _cropNameController),
            const SizedBox(height: 16),

            // Season Dropdown
            DropdownButtonFormField<String>(
              value: _selectedSeason,
              decoration: InputDecoration(
                labelText: "Season",
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(8),
                ),
                filled: true,
                fillColor: Colors.grey[100],
              ),
              items: _seasons.map((String season) {
                return DropdownMenuItem<String>(
                  value: season,
                  child: Text(season),
                );
              }).toList(),
              onChanged: (String? newValue) {
                setState(() {
                  _selectedSeason = newValue;
                });
              },
              hint: const Text("Select Season"),
            ),
            const SizedBox(height: 16),

            // Area
            TextInput(
                label: "Area (acre)",
                controller: _areaController,
                keyboardType: TextInputType.number),
            const SizedBox(height: 16),

            // Sowing Date Picker
            InkWell(
              onTap: _selectSowingDate,
              child: InputDecorator(
                decoration: InputDecoration(
                  labelText: "Sowing Date",
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  filled: true,
                  fillColor: Colors.grey[100],
                  suffixIcon: const Icon(Icons.calendar_today),
                ),
                child: Text(
                  _selectedSowingDate != null
                      ? DateFormat('yyyy-MM-dd').format(_selectedSowingDate!)
                      : 'Select Sowing Date',
                  style: TextStyle(
                    color: _selectedSowingDate != null
                        ? Colors.black
                        : Colors.grey[600],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 24),

            // Save Button
            PrimaryButton(
              title: _isSubmitting ? "Saving..." : "Save Crop",
              onTap: _isSubmitting ? () {} : _saveCrop,
            ),
          ],
        ),
      ),
    );
  }
}
