import 'package:flutter/material.dart';

class AppTheme {
  static const Color softCream = Color(0xFFEAF8F6);
  static const Color softSky = Color(0xFFE3F7FC);
  static const Color softMint = Color(0xFFE8F8F0);
  static const Color accentCoral = Color(0xFF4DD0E1);
  static const Color accentTeal = Color(0xFF26A69A);
  static const Color accentSun = Color(0xFF4FC3F7);
  static const Color logoBlue = Color(0xFF29B6F6);
  static const Color logoGreen = Color(0xFF26C6A8);
  static const Color ink = Color(0xFF1F3A3A);
  static const Color inkSoft = Color(0xFF5F7A7A);

  static ThemeData light() {
    final scheme = ColorScheme.fromSeed(
      seedColor: accentTeal,
      brightness: Brightness.light,
      surface: softCream,
      primary: accentTeal,
      secondary: logoBlue,
    );

    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: softCream,
      splashFactory: InkRipple.splashFactory,
      appBarTheme: const AppBarTheme(
        backgroundColor: Colors.transparent,
        elevation: 0,
        centerTitle: true,
        foregroundColor: ink,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          minimumSize: const Size(64, 56),
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
          backgroundColor: accentTeal,
          foregroundColor: Colors.white,
          textStyle: const TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w800,
            letterSpacing: 0.2,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(22),
          ),
          elevation: 2,
        ),
      ),
      textTheme: const TextTheme(
        headlineLarge: TextStyle(
          fontWeight: FontWeight.w900,
          color: ink,
          height: 1.1,
        ),
        titleLarge: TextStyle(
          fontWeight: FontWeight.w800,
          color: ink,
        ),
        bodyLarge: TextStyle(
          fontWeight: FontWeight.w600,
          color: ink,
        ),
      ),
    );
  }

  static const BoxDecoration pageGradient = BoxDecoration(
    gradient: LinearGradient(
      begin: Alignment.topCenter,
      end: Alignment.bottomCenter,
      colors: [Color(0xFFE8F8F5), softMint, softSky],
    ),
  );

  static const LinearGradient logoGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [logoBlue, logoGreen],
  );
}
