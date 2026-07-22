import 'package:confetti/confetti.dart';
import 'package:flutter/material.dart';

class ConfettiHelper {
  ConfettiHelper()
      : controller = ConfettiController(
          duration: const Duration(seconds: 4),
        );

  final ConfettiController controller;

  static const List<Color> kidColors = [
    Color(0xFFFF5252),
    Color(0xFFFFEB3B),
    Color(0xFF448AFF),
    Color(0xFF69F0AE),
    Color(0xFFFF80AB),
    Color(0xFFFFAB40),
  ];

  void celebrate() => controller.play();

  void dispose() => controller.dispose();
}
