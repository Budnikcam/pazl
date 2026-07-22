import 'dart:math' as math;

import 'package:flutter/material.dart';

/// Breakpoints and scaled sizes for phones / large phones / tablets.
class AppBreakpoints {
  AppBreakpoints._(this.size, this.shortest, this.orientation);

  final Size size;
  final double shortest;
  final Orientation orientation;

  factory AppBreakpoints.of(BuildContext context) {
    final mq = MediaQuery.of(context);
    return AppBreakpoints._(mq.size, mq.size.shortestSide, mq.orientation);
  }

  bool get isTablet => shortest >= 600;
  bool get isLandscape => orientation == Orientation.landscape;

  double get pagePad => isTablet ? 24 : (isLandscape ? 12 : 16);

  double get titleSize => isTablet ? 32 : (isLandscape ? 22 : 28);

  double get subtitleSize => isTablet ? 18 : (isLandscape ? 12 : 15);

  double get animalTitleSize => isTablet ? 26 : 20;

  double get bodySize => isTablet ? 17 : 14;

  int continentColumns(double maxWidth) {
    if (maxWidth >= 1100) return 4;
    if (maxWidth >= 700 || (isTablet && isLandscape)) return 3;
    return 2;
  }

  double continentAspect(double maxWidth) {
    final cols = continentColumns(maxWidth);
    if (cols >= 4) return 0.95;
    if (cols == 3) return 0.9;
    return 0.82;
  }

  /// Puzzle piece core width scales with tray width and device.
  double pieceCoreWidth(double trayWidth) {
    final base = trayWidth / (isTablet ? 5.2 : 4.1);
    final minW = isTablet ? 88.0 : 64.0;
    final maxW = isTablet ? 120.0 : 100.0;
    return base.clamp(minW, maxW);
  }

  double get landscapeChipWidth => isTablet ? 260.0 : 210.0;

  double get mapChipHeight => isTablet ? 88.0 : 72.0;

  EdgeInsets get puzzleBoardPad => EdgeInsets.symmetric(
        horizontal: isLandscape ? (isTablet ? 20 : 8) : (isTablet ? 28 : 14),
      );
}

double scaleFont(BuildContext context, double base) {
  final shortest = MediaQuery.sizeOf(context).shortestSide;
  final factor = (shortest / 390).clamp(0.9, 1.35);
  return base * factor;
}

double clampSize(double value, double min, double max) =>
    math.max(min, math.min(max, value));
