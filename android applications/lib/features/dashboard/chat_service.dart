import 'package:krishi_app/core/network/api_client.dart';

/// AI Assistant via OpenRouter (FREE tier).
/// Set OPENROUTER_API_KEY in ML service .env for full AI replies.
class ChatService {
  static Future<String> sendMessage(
    String message, {
    Map<String, dynamic>? context,
  }) async {
    final data = await ApiClient.mlPost(
      '/ai/chat',
      {
        'message': message,
        'pageContext': context?['page'] ?? 'dashboard',
        'context': context?['page'] ?? 'general',
      },
    );
    return data['response'] ?? data['message'] ?? 'Unable to get response';
  }
}
