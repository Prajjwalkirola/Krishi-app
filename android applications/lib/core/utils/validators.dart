class Validators {
  Validators._(); // private constructor (no object creation)

  /* ================= EMAIL ================= */
  static String? email(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Email is required';
    }

    final emailRegex =
    RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$');

    if (!emailRegex.hasMatch(value.trim())) {
      return 'Enter a valid email address';
    }

    return null;
  }

  /* ================= PHONE ================= */
  static String? phone(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Phone number is required';
    }

    final phoneRegex = RegExp(r'^[6-9]\d{9}$');

    if (!phoneRegex.hasMatch(value.trim())) {
      return 'Enter a valid 10-digit Indian phone number';
    }

    return null;
  }

  /* ================= PASSWORD ================= */
  static String? password(String? value) {
    if (value == null || value.isEmpty) {
      return 'Password is required';
    }

    if (value.length < 6) {
      return 'Password must be at least 6 characters';
    }

    return null;
  }

  /* ================= NAME ================= */
  static String? name(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'This field cannot be empty';
    }

    if (value.trim().length < 3) {
      return 'Minimum 3 characters required';
    }

    return null;
  }

  /* ================= CROP NAME ================= */
  static String? cropName(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Crop name is required';
    }
    return null;
  }

  /* ================= AREA (ACRE) ================= */
  static String? areaInAcre(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Area is required';
    }

    final area = double.tryParse(value);
    if (area == null || area <= 0) {
      return 'Enter a valid area';
    }

    return null;
  }

  /* ================= DATE ================= */
  static String? date(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Date is required';
    }
    return null;
  }

  /* ================= GENERIC REQUIRED ================= */
  static String? required(String? value, {String field = 'This field'}) {
    if (value == null || value.trim().isEmpty) {
      return '$field is required';
    }
    return null;
  }
}