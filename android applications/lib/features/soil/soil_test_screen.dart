import 'package:flutter/material.dart';
import 'package:krishi_app/core/theme/app_color.dart';
import 'package:krishi_app/core/theme/app_text_styles.dart';
import 'package:krishi_app/core/services/location_service.dart';
import 'package:krishi_app/features/soil/soil_test_service.dart';
import 'package:krishi_app/widgets/primary_button.dart';
import 'package:krishi_app/widgets/text_input.dart';

/// Home Soil Test - farmer tests soil at home using prescribed methods
/// and gets condition analysis + recommendations.
class SoilTestScreen extends StatefulWidget {
  const SoilTestScreen({super.key});

  @override
  State<SoilTestScreen> createState() => _SoilTestScreenState();
}

class _SoilTestScreenState extends State<SoilTestScreen> {
  final _formKey = GlobalKey<FormState>();
  final _phController = TextEditingController(text: '6.5');
  final _cropController = TextEditingController();
  final _service = SoilTestService();

  String _nitrogen = 'medium';
  String _phosphorus = 'medium';
  String _potassium = 'medium';
  String _texture = 'loamy';
  String _moisture = 'moist';
  bool _showInstructions = true;
  bool _isLoading = false;
  HomeSoilTestResult? _result;
  Map<String, dynamic>? _soilGridsResult;

  @override
  void dispose() {
    _phController.dispose();
    _cropController.dispose();
    super.dispose();
  }

  Future<void> _getSoilByLocation() async {
    setState(() {
      _isLoading = true;
      _result = null;
      _soilGridsResult = null;
    });
    try {
      final pos = await LocationService.getCurrentLocation();
      if (pos == null) {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Location not available')),
        );
        return;
      }
      final data = await _service.getSoilByLocation(pos.latitude, pos.longitude);
      if (mounted) setState(() => _soilGridsResult = data);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _analyzeSoil() async {
    if (!_formKey.currentState!.validate()) return;

    final ph = double.tryParse(_phController.text.trim());
    if (ph == null || ph < 3.5 || ph > 10) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Enter valid pH (3.5 - 10)')),
      );
      return;
    }

    setState(() {
      _isLoading = true;
      _result = null;
      _soilGridsResult = null;
    });

    try {
      final result = await _service.analyzeHomeSoil(
        ph: ph,
        nitrogen: _nitrogen,
        phosphorus: _phosphorus,
        potassium: _potassium,
        soilTexture: _texture,
        moisture: _moisture,
        cropName: _cropController.text.trim().isEmpty
            ? null
            : _cropController.text.trim(),
      );
      if (mounted) setState(() => _result = result);
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Home Soil Test'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _buildInstructionsSection(),
              const SizedBox(height: 24),
              _buildTestForm(),
              const SizedBox(height: 24),
              OutlinedButton.icon(
                onPressed: _isLoading ? null : _getSoilByLocation,
                icon: const Icon(Icons.location_on, size: 18),
                label: const Text('Get Soil from My Location (SoilGrids)'),
              ),
              const SizedBox(height: 12),
              if (_isLoading)
                const Center(child: CircularProgressIndicator())
              else
                PrimaryButton(title: 'Analyze Home Test', onTap: _analyzeSoil),
              if (_soilGridsResult != null) _buildSoilGridsCard(),
              if (_result != null) ...[
                const SizedBox(height: 24),
                _buildResultCard(),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildInstructionsSection() {
    return Card(
      color: AppColors.primary.withOpacity(0.08),
      child: InkWell(
        onTap: () => setState(() => _showInstructions = !_showInstructions),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Icon(Icons.science, color: AppColors.primary),
                  const SizedBox(width: 12),
                  Text(
                    'Prescribed Test Methods',
                    style: AppTextStyles.cardTitle,
                  ),
                  const Spacer(),
                  Icon(
                    _showInstructions ? Icons.expand_less : Icons.expand_more,
                  ),
                ],
              ),
              if (_showInstructions) ...[
                const SizedBox(height: 12),
                _instructionItem(
                  '1. pH Test',
                  'Use pH strips (3.5-10) or vinegar+baking soda: vinegar fizzes=alkaline, baking soda fizzes=acidic.',
                ),
                _instructionItem(
                  '2. Texture Test',
                  'Squeeze damp soil: Clay=sticky ball, Sandy=crumbles, Loamy=holds shape but breaks, Silty=smooth.',
                ),
                _instructionItem(
                  '3. NPK Test',
                  'Use home soil test kit. Compare color to chart: Low/Medium/High for N, P, K.',
                ),
                _instructionItem(
                  '4. Moisture Test',
                  'Squeeze soil: Dry=no water, Moist=holds shape, Wet=water seeps.',
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _instructionItem(String title, String desc) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: const TextStyle(fontWeight: FontWeight.w600)),
          Text(desc, style: AppTextStyles.small),
        ],
      ),
    );
  }

  Widget _buildTestForm() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Enter Test Results', style: AppTextStyles.cardTitle),
            const SizedBox(height: 16),
            TextInput(
              label: 'pH (3.5 - 10)',
              controller: _phController,
              keyboardType: TextInputType.number,
            ),
            const SizedBox(height: 16),
            _dropdown('Nitrogen (N)', _nitrogen, ['low', 'medium', 'high'],
                (v) => setState(() => _nitrogen = v)),
            const SizedBox(height: 12),
            _dropdown('Phosphorus (P)', _phosphorus, ['low', 'medium', 'high'],
                (v) => setState(() => _phosphorus = v)),
            const SizedBox(height: 12),
            _dropdown('Potassium (K)', _potassium, ['low', 'medium', 'high'],
                (v) => setState(() => _potassium = v)),
            const SizedBox(height: 12),
            _dropdown('Soil Texture', _texture,
                ['clay', 'sandy', 'loamy', 'silty'],
                (v) => setState(() => _texture = v)),
            const SizedBox(height: 12),
            _dropdown('Moisture', _moisture, ['dry', 'moist', 'wet'],
                (v) => setState(() => _moisture = v)),
            const SizedBox(height: 12),
            TextInput(
              label: 'Crop to grow (optional)',
              controller: _cropController,
            ),
          ],
        ),
      ),
    );
  }

  Widget _dropdown(
    String label,
    String value,
    List<String> options,
    ValueChanged<String> onChanged,
  ) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(
        labelText: label,
        border: const OutlineInputBorder(),
      ),
      items: options.map((o) {
        return DropdownMenuItem(
          value: o,
          child: Text(o[0].toUpperCase() + o.substring(1)),
        );
      }).toList(),
      onChanged: (v) => v != null ? onChanged(v) : null,
    );
  }

  Widget _buildSoilGridsCard() {
    final d = _soilGridsResult!;
    return Card(
      margin: const EdgeInsets.only(top: 20),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.terrain, color: AppColors.primary),
                const SizedBox(width: 8),
                Text('SoilGrids Data', style: AppTextStyles.cardTitle),
                if (d['source'] == 'SoilGrids')
                  const Padding(
                    padding: EdgeInsets.only(left: 8),
                    child: Text('(Live)', style: TextStyle(fontSize: 11, color: Colors.green)),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Text('pH: ${d['ph'] ?? '-'}'),
            Text('Texture: ${d['soil_texture'] ?? '-'}'),
            Text('Organic Carbon: ${d['organic_carbon'] ?? '-'}%'),
            Text('Clay: ${d['clay'] ?? '-'}% | Sand: ${d['sand'] ?? '-'}% | Silt: ${d['silt'] ?? '-'}%'),
            Text('Nitrogen: ${d['nitrogen'] ?? '-'}'),
          ],
        ),
      ),
    );
  }

  Widget _buildResultCard() {
    final r = _result!;
    final scoreColor = r.soilHealthScore >= 70
        ? AppColors.success
        : r.soilHealthScore >= 50
            ? AppColors.warning
            : AppColors.danger;

    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: scoreColor.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(Icons.analytics, color: scoreColor, size: 32),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Soil Health: ${r.soilHealthScore.toStringAsFixed(1)}/100',
                        style: TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 18,
                          color: scoreColor,
                        ),
                      ),
                      Text(
                        r.fertilityClass,
                        style: AppTextStyles.subHeading,
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: r.soilHealthScore / 100,
                minHeight: 8,
                backgroundColor: Colors.grey.shade200,
                color: scoreColor,
              ),
            ),
            const SizedBox(height: 20),
            _resultSection('pH Status', r.phStatus),
            if (r.deficiencies.isNotEmpty)
              _resultSection('Deficiencies', r.deficiencies.join('\n• ')),
            _resultSection('Recommendations', r.recommendations.join('\n• ')),
            _resultSection('Fertilizer Advice', r.fertilizerAdvice.join('\n• ')),
            const SizedBox(height: 12),
            Text(
              'Confidence: ${(r.confidence * 100).toInt()}%',
              style: AppTextStyles.small,
            ),
          ],
        ),
      ),
    );
  }

  Widget _resultSection(String title, String content) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: const TextStyle(
              fontWeight: FontWeight.w600,
              fontSize: 14,
            ),
          ),
          const SizedBox(height: 6),
          Text(content, style: AppTextStyles.small),
        ],
      ),
    );
  }
}
