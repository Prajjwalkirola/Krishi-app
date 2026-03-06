import 'package:flutter/material.dart';
import 'package:krishi_app/core/theme/app_color.dart';
import 'package:krishi_app/features/auth/auth_service.dart';

class AppDrawer extends StatelessWidget {
  final Function(String route)? onNavigate;

  const AppDrawer({super.key, this.onNavigate});

  void _navigate(BuildContext context, String route) {
    Navigator.pop(context); // close drawer
    if (onNavigate != null) {
      onNavigate!(route);
    } else {
      Navigator.pushNamed(context, route);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Drawer(
      backgroundColor: Colors.white,
      child: Column(
        children: [
          _buildHeader(),
          Expanded(
            child: ListView(
              padding: EdgeInsets.zero,
              children: [
                _drawerItem(
                  context,
                  icon: Icons.dashboard,
                  title: 'Dashboard',
                  route: '/dashboard',
                ),
                _drawerItem(
                  context,
                  icon: Icons.agriculture,
                  title: 'My Crops',
                  route: '/crops',
                ),
                _drawerItem(
                  context,
                  icon: Icons.add_circle_outline,
                  title: 'Add Crop',
                  route: '/add-crop',
                ),
                _drawerItem(
                  context,
                  icon: Icons.task_alt,
                  title: 'Tasks',
                  route: '/tasks',
                ),
                const Divider(),

                _drawerItem(
                  context,
                  icon: Icons.cloud,
                  title: 'Weather Prediction',
                  route: '/weather',
                ),
                _drawerItem(
                  context,
                  icon: Icons.terrain,
                  title: 'Soil Analysis',
                  route: '/soil',
                ),
                _drawerItem(
                  context,
                  icon: Icons.bar_chart,
                  title: 'Yield Prediction',
                  route: '/yield',
                ),
                _drawerItem(
                  context,
                  icon: Icons.camera_alt,
                  title: 'Crop Health (Camera)',
                  route: '/crop-health',
                ),

                const Divider(),

                _drawerItem(
                  context,
                  icon: Icons.person,
                  title: 'Profile',
                  route: '/profile',
                ),
                _drawerItem(
                  context,
                  icon: Icons.support_agent,
                  title: 'Help & Support',
                  route: '/support',
                ),
              ],
            ),
          ),
          _logoutItem(context),
        ],
      ),
    );
  }

  /* ================= HEADER ================= */

  Widget _buildHeader() {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.only(top: 50, bottom: 20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [
            AppColors.primary,
            AppColors.secondary,
          ],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
      ),
      child: Column(
        children: const [
          CircleAvatar(
            radius: 36,
            backgroundImage: AssetImage('assets/images/profile_avatar.png'),
          ),
          SizedBox(height: 12),
          Text(
            'Welcome Farmer',
            style: TextStyle(
              color: Colors.white,
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          SizedBox(height: 4),
          Text(
            'Krishi Smart Assistant',
            style: TextStyle(
              color: Colors.white70,
              fontSize: 13,
            ),
          ),
        ],
      ),
    );
  }

  /* ================= DRAWER ITEM ================= */

  Widget _drawerItem(
      BuildContext context, {
        required IconData icon,
        required String title,
        required String route,
      }) {
    return ListTile(
      leading: Icon(icon, color: AppColors.primary),
      title: Text(
        title,
        style: const TextStyle(
          fontSize: 15,
          fontWeight: FontWeight.w500,
        ),
      ),
      onTap: () => _navigate(context, route),
    );
  }

  /* ================= LOGOUT ================= */

  Widget _logoutItem(BuildContext context) {
    return SafeArea(
      child: ListTile(
        leading: const Icon(Icons.logout, color: Colors.red),
        title: const Text(
          'Logout',
          style: TextStyle(
            color: Colors.red,
            fontWeight: FontWeight.w600,
          ),
        ),
        onTap: () async {
          Navigator.pop(context);
          await AuthService().signOut();
          // AuthGate will automatically show LoginScreen
        },
      ),
    );
  }
}