import 'package:flutter/material.dart';
import '../../features/auth/login_screen.dart';
import '../../features/auth/signup_screen.dart';
import '../../features/home/home_screen.dart';
import '../../features/dashboard/dashboard_screen.dart';
import '../../features/camera/disease_detection_screen.dart';
import '../../features/crop/crop_list_screen.dart';
import '../../features/crop/add_crop_screen.dart';
import '../../features/task/task_calender_screen.dart';
import '../../features/prediction/weather_screen.dart';
import '../../features/soil/soil_test_screen.dart';
import '../../features/prediction/yield_screen.dart';
import '../../features/market/market_screen.dart';
import '../../features/profile/profile_screen.dart';
import '../../features/profile/settings_screen.dart';
import '../../features/profile/edit_profile_screen.dart';
import '../../features/voice/ivr_info_screen.dart';

class RouteGenerator {
  static Route<dynamic> generate(RouteSettings settings) {
    switch (settings.name) {
      case '/':
      case '/home':
        return MaterialPageRoute(builder: (_) => const HomeScreen());

      case '/login':
        return MaterialPageRoute(builder: (_) => const LoginScreen());

      case '/signup':
        return MaterialPageRoute(builder: (_) => const SignupScreen());

      case '/dashboard':
        return MaterialPageRoute(builder: (_) => const DashboardScreen());

      case '/crops':
        return MaterialPageRoute(builder: (_) => const CropListScreen());

      case '/add-crop':
        return MaterialPageRoute(builder: (_) => const AddCropScreen());

      case '/tasks':
        return MaterialPageRoute(builder: (_) => const TaskCalendarScreen());

      case '/calendar':
        return MaterialPageRoute(builder: (_) => const TaskCalendarScreen());

      case '/disease':
      case '/crop-health':
        return MaterialPageRoute(builder: (_) => const DiseaseDetectionScreen());

      case '/market':
        return MaterialPageRoute(builder: (_) => const MarketScreen());

      case '/weather':
        return MaterialPageRoute(builder: (_) => const WeatherScreen());

      case '/soil':
        return MaterialPageRoute(builder: (_) => const SoilTestScreen());

      case '/yield':
        return MaterialPageRoute(builder: (_) => const YieldScreen());

      case '/profile':
        return MaterialPageRoute(builder: (_) => const ProfileScreen());

      case '/settings':
        return MaterialPageRoute(builder: (_) => const SettingsScreen());

      case '/edit-profile':
        return MaterialPageRoute(builder: (_) => const EditProfileScreen());

      case '/ivr-info':
        return MaterialPageRoute(builder: (_) => const IVRInfoScreen());

      case '/support':
        return MaterialPageRoute(builder: (_) => const _SupportScreen());

      default:
        return MaterialPageRoute(
          builder: (_) => const Scaffold(
            body: Center(child: Text('Page not found')),
          ),
        );
    }
  }
}

class _SupportScreen extends StatelessWidget {
  const _SupportScreen();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Help & Support')),
      body: const Padding(
        padding: EdgeInsets.all(16),
        child: Text(
          'Call AI Helpline from the Voice module or use AI chat for instant support.',
        ),
      ),
    );
  }
}
