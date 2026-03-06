import 'package:flutter/material.dart';
import 'app_color.dart';

class AppTextStyles {
  // 🔠 Main Headings
  static const TextStyle heading = TextStyle(
    fontSize: 22,
    fontWeight: FontWeight.bold,
    color: AppColors.textDark,
  );

  // 🔹 Sub headings
  static const TextStyle subHeading = TextStyle(
    fontSize: 16,
    color: AppColors.textLight,
  );

  // 🧾 Card titles
  static const TextStyle cardTitle = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w600,
    color: AppColors.textDark,
  );

  // 📝 Small / helper text
  static const TextStyle small = TextStyle(
    fontSize: 13,
    color: AppColors.textLight,
  );

  // ✅ BUTTON TEXT STYLE (THIS FIXES YOUR ERROR)
  static const button = TextStyle(
    fontSize: 15,
    fontWeight: FontWeight.w600,
    color: Colors.white,
    letterSpacing: 0.5,
  );
}