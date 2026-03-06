import 'package:flutter/material.dart';
import '../constants/app_routes.dart';

class BaseScaffold extends StatelessWidget {
  final Widget body;
  final String title;

  const BaseScaffold({
    super.key,
    required this.body,
    required this.title,
  });

  void _navigate(BuildContext context, String route) {
    Navigator.pushNamed(context, route);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        backgroundColor: const Color(0xFF2E7D32),
        actions: [
          PopupMenuButton<String>(
            onSelected: (value) => _navigate(context, value),
            itemBuilder: (context) => [
              PopupMenuItem(
                  value: AppRoutes.dashboard,
                  child: const Text('Dashboard')),
              PopupMenuItem(
                  value: AppRoutes.disease,
                  child: const Text('Disease Detection')),
              PopupMenuItem(
                  value: AppRoutes.market,
                  child: const Text('Market Prices')),
              PopupMenuItem(
                  value: AppRoutes.profile,
                  child: const Text('Profile')),
            ],
          )
        ],
      ),
      body: body,
    );
  }
}