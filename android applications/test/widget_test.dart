import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_app/main.dart';

void main() {
  testWidgets('Krishi app loads successfully', (WidgetTester tester) async {
    // Build app
    await tester.pumpWidget(const KrishiApp());

    // Verify app renders something
    expect(find.byType(KrishiApp), findsOneWidget);
  });
}