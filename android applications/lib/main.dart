import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:krishi_app/features/auth/login_screen.dart';
import 'package:krishi_app/features/home/home_screen.dart';
import 'package:krishi_app/features/onboarding/first_launch_setup_screen.dart';
import 'package:krishi_app/core/utils/route_generator.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const KrishiApp());
}

class KrishiApp extends StatelessWidget {
  const KrishiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Krishi App',
      theme: ThemeData(
        primaryColor: const Color(0xFF2E7D32),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF2E7D32),
          primary: const Color(0xFF2E7D32),
        ),
        useMaterial3: true,
      ),
      home: const AppBootstrapGate(),
      onGenerateRoute: RouteGenerator.generate,
    );
  }
}

class AppBootstrapGate extends StatefulWidget {
  const AppBootstrapGate({super.key});

  @override
  State<AppBootstrapGate> createState() => _AppBootstrapGateState();
}

class _AppBootstrapGateState extends State<AppBootstrapGate> {
  bool _loading = true;
  bool _onboardingCompleted = false;
  bool _firebaseReady = false;
  String? _firebaseError;

  @override
  void initState() {
    super.initState();
    _bootstrap();
  }

  Future<void> _bootstrap() async {
    String? firebaseError;
    bool firebaseReady = false;
    try {
      await Firebase.initializeApp().timeout(const Duration(seconds: 10));
      firebaseReady = true;
    } catch (e) {
      firebaseError = e.toString();
      debugPrint('Firebase init skipped: $e');
    }

    final prefs = await SharedPreferences.getInstance();
    final onboardingCompleted = prefs.getBool('onboarding_completed') ?? false;

    if (!mounted) return;
    setState(() {
      _onboardingCompleted = onboardingCompleted;
      _firebaseReady = firebaseReady;
      _firebaseError = firebaseError;
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    if (!_onboardingCompleted) {
      return FirstLaunchSetupScreen(
        onCompleted: () {
          if (mounted) {
            setState(() => _onboardingCompleted = true);
          }
        },
      );
    }

    return AuthGate(
      firebaseReady: _firebaseReady,
      firebaseError: _firebaseError,
    );
  }
}

/// Auth gate - app will not open main content without login/signup.
/// Shows splash while checking auth, then Login or Home.
class AuthGate extends StatelessWidget {
  final bool firebaseReady;
  final String? firebaseError;

  const AuthGate({
    super.key,
    required this.firebaseReady,
    this.firebaseError,
  });

  Future<bool> _hasBackendSession() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getBool('backend_session_active') ?? false;
  }

  @override
  Widget build(BuildContext context) {
    if (!firebaseReady) {
      return FutureBuilder<bool>(
        future: _hasBackendSession(),
        builder: (context, sessionSnapshot) {
          if (sessionSnapshot.connectionState == ConnectionState.waiting) {
            return const Scaffold(
              body: Center(child: CircularProgressIndicator()),
            );
          }
          if (sessionSnapshot.data == true) {
            return const HomeScreen();
          }
          return LoginScreen(
            firebaseEnabled: false,
            firebaseError: firebaseError,
          );
        },
      );
    }

    return StreamBuilder<User?>(
      stream: FirebaseAuth.instance.authStateChanges(),
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Scaffold(
            body: Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  CircularProgressIndicator(color: Color(0xFF2E7D32)),
                  SizedBox(height: 16),
                  Text('Loading...'),
                ],
              ),
            ),
          );
        }
        if (snapshot.hasData && snapshot.data != null) {
          return const HomeScreen();
        }

        return FutureBuilder<bool>(
          future: _hasBackendSession(),
          builder: (context, sessionSnapshot) {
            if (sessionSnapshot.connectionState == ConnectionState.waiting) {
              return const Scaffold(
                body: Center(child: CircularProgressIndicator()),
              );
            }
            if (sessionSnapshot.data == true) {
              return const HomeScreen();
            }
            return const LoginScreen(firebaseEnabled: true);
          },
        );
      },
    );
  }
}
