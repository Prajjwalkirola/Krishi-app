import 'package:flutter/material.dart';

class QuickActions extends StatelessWidget {
  const QuickActions({super.key});

  Widget actionCard(
      {required IconData icon,
        required String title,
        required String subtitle}) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 36, color: Colors.green),
          const SizedBox(height: 12),
          Text(title,
              style:
              const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
          const SizedBox(height: 6),
          Text(subtitle, style: const TextStyle(color: Colors.grey)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      mainAxisSpacing: 16,
      crossAxisSpacing: 16,
      children: [
        actionCard(
            icon: Icons.eco,
            title: "Disease Detection",
            subtitle: "Scan crop health"),
        actionCard(
            icon: Icons.science,
            title: "Fertilizer",
            subtitle: "NPK Recommendation"),
        actionCard(
            icon: Icons.calendar_month,
            title: "Crop Calendar",
            subtitle: "Schedules"),
        actionCard(
            icon: Icons.trending_up,
            title: "Market Prices",
            subtitle: "Live trends"),
      ],
    );
  }
}