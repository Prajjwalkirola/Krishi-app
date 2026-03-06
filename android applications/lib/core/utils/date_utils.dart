import 'package:intl/intl.dart';

class DateUtilsKrishi {
  DateUtilsKrishi._(); // private constructor (no object creation)

  /* ================= BASIC FORMATS ================= */

  /// 26 Jan 2026
  static String formatDate(DateTime date) {
    return DateFormat('dd MMM yyyy').format(date);
  }

  /// 26-01-2026
  static String formatDateNumeric(DateTime date) {
    return DateFormat('dd-MM-yyyy').format(date);
  }

  /// 26 Jan 2026, 10:45 AM
  static String formatDateTime(DateTime date) {
    return DateFormat('dd MMM yyyy, hh:mm a').format(date);
  }

  /// 10:45 AM
  static String formatTime(DateTime date) {
    return DateFormat('hh:mm a').format(date);
  }

  /* ================= API HELPERS ================= */

  /// Convert DateTime → API string (yyyy-MM-dd)
  static String toApiDate(DateTime date) {
    return DateFormat('yyyy-MM-dd').format(date);
  }

  /// Parse API date → DateTime
  static DateTime fromApiDate(String date) {
    return DateTime.parse(date);
  }

  /* ================= RELATIVE TIME ================= */

  /// "Today", "Tomorrow", "Yesterday", "26 Jan"
  static String relativeDate(DateTime date) {
    final now = DateTime.now();
    final difference = date.difference(now).inDays;

    if (difference == 0) return "Today";
    if (difference == 1) return "Tomorrow";
    if (difference == -1) return "Yesterday";

    return formatDate(date);
  }

  /* ================= TASK / CROP LOGIC ================= */

  /// Check if task is overdue
  static bool isOverdue(DateTime dueDate) {
    return DateTime.now().isAfter(dueDate);
  }

  /// Days remaining for task
  static int daysRemaining(DateTime dueDate) {
    return dueDate.difference(DateTime.now()).inDays;
  }

  /* ================= DATE PICKER ================= */

  /// Initial date for pickers
  static DateTime today() => DateTime.now();

  /// Default sowing date (today)
  static DateTime defaultSowingDate() => DateTime.now();

  /// Max future date allowed
  static DateTime maxFutureDate() =>
      DateTime.now().add(const Duration(days: 365));

  /* ================= SAFETY ================= */

  /// Safe parse (null-safe)
  static DateTime? tryParse(String? value) {
    if (value == null || value.isEmpty) return null;
    try {
      return DateTime.parse(value);
    } catch (_) {
      return null;
    }
  }
}