import 'package:flutter/material.dart';
import 'package:krishi_app/features/auth/auth_service.dart';
import 'package:krishi_app/core/theme/app_text_styles.dart';
import 'package:krishi_app/widgets/primary_button.dart';
import 'package:krishi_app/widgets/text_input.dart';
import 'package:krishi_app/features/auth/google_auth_button.dart';

class LoginScreen extends StatefulWidget {
  final bool firebaseEnabled;
  final String? firebaseError;

  const LoginScreen({
    super.key,
    this.firebaseEnabled = true,
    this.firebaseError,
  });

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final phoneCtrl = TextEditingController();
  final otpCtrl = TextEditingController();
  final passCtrl = TextEditingController();
  final authService = AuthService();
  bool _isLoading = false;
  bool _otpMode = false;
  String? _lastOtp;

  @override
  void initState() {
    super.initState();
    _otpMode = !widget.firebaseEnabled;
  }

  @override
  void dispose() {
    phoneCtrl.dispose();
    otpCtrl.dispose();
    passCtrl.dispose();
    super.dispose();
  }

  Future<void> _handleLogin() async {
    if (!widget.firebaseEnabled) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Email login unavailable. Use OTP login.')),
      );
      return;
    }

    final email = phoneCtrl.text.trim();
    final password = passCtrl.text.trim();

    if (email.isEmpty || password.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please fill all fields')),
      );
      return;
    }

    setState(() => _isLoading = true);
    try {
      await authService.signInWithEmailAndPassword(
        email: email,
        password: password,
      );
      // AuthGate will automatically show HomeScreen on auth state change
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Login failed: ${e.toString()}')),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _requestOtp() async {
    final phone = phoneCtrl.text.trim();
    if (phone.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Enter mobile number')),
      );
      return;
    }

    setState(() => _isLoading = true);
    try {
      final result = await authService.requestOtp(phone);
      setState(() {
        _lastOtp = result['otp']?.toString();
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('OTP sent successfully')),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.toString())),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _verifyOtp() async {
    final phone = phoneCtrl.text.trim();
    final otp = otpCtrl.text.trim();
    if (phone.isEmpty || otp.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Enter phone and OTP')),
      );
      return;
    }

    setState(() => _isLoading = true);
    try {
      await authService.verifyOtp(phone, otp);
      if (!mounted) return;
      Navigator.pushReplacementNamed(context, '/home');
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.toString())),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text("Krishi Login", style: AppTextStyles.heading),
            const SizedBox(height: 30),
            if (!widget.firebaseEnabled) ...[
              const Text(
                'Cloud auth is unavailable on this device. Continue with mobile OTP.',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 12, color: Colors.grey),
              ),
              if (widget.firebaseError != null) ...[
                const SizedBox(height: 6),
                Text(
                  widget.firebaseError!,
                  textAlign: TextAlign.center,
                  style: const TextStyle(fontSize: 11, color: Colors.grey),
                ),
              ],
              const SizedBox(height: 10),
            ],
            TextInput(
              label: _otpMode ? "Mobile Number" : "Email",
              controller: phoneCtrl,
            ),
            const SizedBox(height: 12),
            if (_otpMode) ...[
              TextInput(label: "OTP", controller: otpCtrl),
              if (_lastOtp != null) ...[
                const SizedBox(height: 8),
                Text(
                  'Dev OTP: $_lastOtp',
                  style: const TextStyle(fontSize: 12, color: Colors.grey),
                ),
              ],
            ] else ...[
              TextInput(label: "Password", controller: passCtrl, obscure: true),
            ],
            const SizedBox(height: 20),
            if (_isLoading)
              const CircularProgressIndicator()
            else if (_otpMode)
              Column(
                children: [
                  PrimaryButton(
                    title: "Request OTP",
                    onTap: _requestOtp,
                  ),
                  const SizedBox(height: 10),
                  PrimaryButton(
                    title: "Verify OTP",
                    onTap: _verifyOtp,
                  ),
                ],
              )
            else
              PrimaryButton(
                title: "Login",
                onTap: _handleLogin,
              ),
            const SizedBox(height: 16),
            if (!_isLoading && !_otpMode && widget.firebaseEnabled)
              GoogleAuthButton(onTap: () async {
                final messenger = ScaffoldMessenger.of(context);
                setState(() => _isLoading = true);
                try {
                  await authService.signInWithGoogle();
                } catch (e) {
                  if (mounted) {
                    messenger.showSnackBar(
                      SnackBar(content: Text(e.toString())),
                    );
                  }
                } finally {
                  if (mounted) setState(() => _isLoading = false);
                }
              }),
            const SizedBox(height: 16),
            if (widget.firebaseEnabled) ...[
              TextButton(
                onPressed: _isLoading
                    ? null
                    : () => setState(() => _otpMode = !_otpMode),
                child: Text(
                  _otpMode ? "Use Email Login" : "Use Mobile OTP Login",
                ),
              ),
              const SizedBox(height: 8),
              TextButton(
                onPressed: _isLoading
                    ? null
                    : () => Navigator.pushNamed(context, '/signup'),
                child: const Text("Create Account"),
              ),
            ]
          ],
        ),
      ),
    );
  }
}
