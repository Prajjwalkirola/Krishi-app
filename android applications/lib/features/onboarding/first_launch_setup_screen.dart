import 'package:flutter/material.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../core/theme/app_color.dart';
import '../../core/utils/permission_utils.dart';

class FirstLaunchSetupScreen extends StatefulWidget {
  final VoidCallback onCompleted;

  const FirstLaunchSetupScreen({super.key, required this.onCompleted});

  @override
  State<FirstLaunchSetupScreen> createState() => _FirstLaunchSetupScreenState();
}

class _FirstLaunchSetupScreenState extends State<FirstLaunchSetupScreen> {
  String _language = 'en';
  bool _requesting = false;

  Future<void> _finishSetup() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('app_language', _language);
    await prefs.setBool('onboarding_completed', true);
    if (mounted) {
      widget.onCompleted();
    }
  }

  Future<void> _requestAllPermissions() async {
    setState(() => _requesting = true);
    await PermissionUtils.requestAllCritical();
    if (mounted) {
      setState(() => _requesting = false);
    }
  }

  Future<bool> _isGranted(Permission permission) async {
    return permission.isGranted;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFFFF9EC),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: ListView(
            children: [
              const SizedBox(height: 8),
              const Icon(Icons.agriculture, size: 56, color: AppColors.primary),
              const SizedBox(height: 12),
              const Text(
                'Krishi Smart Assistant',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 6),
              const Text(
                'Smart Farming. Smart Future.',
                textAlign: TextAlign.center,
                style: TextStyle(color: Colors.black54),
              ),
              const SizedBox(height: 24),
              _buildLanguagePicker(),
              const SizedBox(height: 20),
              _permissionCard(
                icon: Icons.location_on,
                title: 'Location Access',
                subtitle: 'Needed for weather, soil insights, and mandi prices.',
                permission: Permission.location,
              ),
              _permissionCard(
                icon: Icons.camera_alt,
                title: 'Camera Access',
                subtitle: 'Needed to scan crop disease from leaf photos.',
                permission: Permission.camera,
              ),
              _permissionCard(
                icon: Icons.mic,
                title: 'Microphone Access',
                subtitle: 'Needed for voice queries and call-based AI support.',
                permission: Permission.microphone,
              ),
              _permissionCard(
                icon: Icons.folder,
                title: 'Storage Access',
                subtitle: 'Needed to upload and view crop photos offline.',
                permission: Permission.storage,
              ),
              const SizedBox(height: 16),
              ElevatedButton.icon(
                onPressed: _requesting ? null : _requestAllPermissions,
                icon: _requesting
                    ? const SizedBox(
                        width: 16,
                        height: 16,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Icon(Icons.verified_user),
                label: Text(_requesting ? 'Requesting...' : 'Grant Permissions'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.primary,
                  foregroundColor: Colors.white,
                  minimumSize: const Size.fromHeight(48),
                ),
              ),
              const SizedBox(height: 10),
              OutlinedButton(
                onPressed: _finishSetup,
                child: const Text('Continue to App'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildLanguagePicker() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          children: [
            const Icon(Icons.language, color: AppColors.primary),
            const SizedBox(width: 10),
            const Expanded(
              child: Text(
                'Preferred Language',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
            ),
            DropdownButton<String>(
              value: _language,
              items: const [
                DropdownMenuItem(value: 'en', child: Text('English')),
                DropdownMenuItem(value: 'hi', child: Text('Hindi')),
                DropdownMenuItem(value: 'mr', child: Text('Marathi')),
                DropdownMenuItem(value: 'ta', child: Text('Tamil')),
              ],
              onChanged: (value) {
                if (value != null) {
                  setState(() => _language = value);
                }
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _permissionCard({
    required IconData icon,
    required String title,
    required String subtitle,
    required Permission permission,
  }) {
    return FutureBuilder<bool>(
      future: _isGranted(permission),
      builder: (context, snapshot) {
        final granted = snapshot.data ?? false;
        return Card(
          child: ListTile(
            leading: Icon(icon, color: granted ? Colors.green : AppColors.primary),
            title: Text(title),
            subtitle: Text(subtitle),
            trailing: Icon(
              granted ? Icons.check_circle : Icons.info_outline,
              color: granted ? Colors.green : Colors.orange,
            ),
          ),
        );
      },
    );
  }
}
