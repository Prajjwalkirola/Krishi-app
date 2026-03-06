import 'package:flutter/material.dart';

class GoogleAuthButton extends StatelessWidget {
  final VoidCallback? onTap;
  const GoogleAuthButton({super.key, this.onTap});

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      icon: const Icon(Icons.g_mobiledata, size: 32),
      label: const Text("Continue with Google"),
      onPressed: onTap,
    );
  }
}