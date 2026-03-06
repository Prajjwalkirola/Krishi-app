import 'package:firebase_auth/firebase_auth.dart';
import 'package:google_sign_in/google_sign_in.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../../core/network/network_config.dart';

class AuthService {
  final GoogleSignIn _googleSignIn = GoogleSignIn();

  String get baseUrl => NetworkConfig.backendBase;

  FirebaseAuth _requireAuth() {
    try {
      return FirebaseAuth.instance;
    } catch (_) {
      throw Exception(
        'Cloud authentication is unavailable right now. Use mobile OTP login.',
      );
    }
  }

  Future<UserCredential> signInWithGoogle() async {
    final auth = _requireAuth();
    final GoogleSignInAccount? googleUser = await _googleSignIn.signIn();
    final GoogleSignInAuthentication? googleAuth =
        await googleUser?.authentication;

    final AuthCredential credential = GoogleAuthProvider.credential(
      accessToken: googleAuth?.accessToken,
      idToken: googleAuth?.idToken,
    );

    return await auth.signInWithCredential(credential);
  }

  Future<void> signOut() async {
    try {
      await _requireAuth().signOut();
      await _googleSignIn.signOut();
    } catch (_) {
      // Allow local backend-session logout even when Firebase is unavailable.
    }
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('backend_session_active', false);
  }

  Future<UserCredential> signInWithEmailAndPassword({
    required String email,
    required String password,
  }) async {
    return await _requireAuth().signInWithEmailAndPassword(
      email: email,
      password: password,
    );
  }

  Future<UserCredential> createUserWithEmailAndPassword({
    required String email,
    required String password,
  }) async {
    return await _requireAuth().createUserWithEmailAndPassword(
      email: email,
      password: password,
    );
  }

  Future<void> updateDisplayName(String name) async {
    await _requireAuth().currentUser?.updateDisplayName(name);
  }

  Future<String> getWelcomeMessage(String name) async {
    final hour = DateTime.now().hour;
    final period =
        hour < 12 ? 'morning' : (hour < 17 ? 'afternoon' : 'evening');
    return 'Good $period, $name. Ready to optimize your farming?';
  }

  Future<Map<String, dynamic>> requestOtp(String phone) async {
    return _postWithFallback('/auth/otp/request', {'phone': phone});
  }

  Future<Map<String, dynamic>> verifyOtp(String phone, String otp) async {
    final result = await _postWithFallback('/auth/otp/verify', {
      'phone': phone,
      'otp': otp,
    });
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('backend_session_active', true);
    return result;
  }

  Future<bool> hasBackendSession() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getBool('backend_session_active') ?? false;
  }

  Future<Map<String, dynamic>> _postWithFallback(
    String endpoint,
    Map<String, dynamic> payload,
  ) async {
    Exception? lastError;
    for (final base in NetworkConfig.backendBaseCandidates) {
      try {
        final response = await http
            .post(
              Uri.parse('$base$endpoint'),
              headers: {'Content-Type': 'application/json'},
              body: jsonEncode(payload),
            )
            .timeout(const Duration(seconds: 10));
        if (response.statusCode == 200) {
          return jsonDecode(response.body) as Map<String, dynamic>;
        }
        lastError = Exception(response.body);
      } catch (e) {
        lastError = Exception(e.toString());
      }
    }
    throw Exception(
      'Request failed for $endpoint: ${lastError ?? 'all endpoints failed'}',
    );
  }
}
