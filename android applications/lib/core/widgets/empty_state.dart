import 'package:flutter/material.dart';
import 'package:krishi_app/core/theme/app_color.dart';

class EmptyState extends StatelessWidget {
  final String title;
  final String message;
  final String? assetPath;
  final IconData? icon;
  final Widget? actionButton;

  const EmptyState({
    super.key,
    required this.title,
    required this.message,
    this.assetPath,
    this.icon,
    this.actionButton,
  });

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            _buildVisual(),
            const SizedBox(height: 20),
            Text(
              title,
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: AppColors.textDark,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              message,
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 14,
                color: AppColors.textLight,
              ),
            ),
            if (actionButton != null) ...[
              const SizedBox(height: 20),
              actionButton!,
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildVisual() {
    if (assetPath != null) {
      return Image.asset(
        assetPath!,
        height: 140,
        fit: BoxFit.contain,
      );
    }

    return Container(
      height: 110,
      width: 110,
      decoration: BoxDecoration(
        color: AppColors.primary.withOpacity(0.08),
        shape: BoxShape.circle,
      ),
      child: Icon(
        icon ?? Icons.inbox_outlined,
        size: 56,
        color: AppColors.primary,
      ),
    );
  }
}