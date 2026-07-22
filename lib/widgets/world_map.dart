import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../data/animals_data.dart';
import '../models/animal.dart';
import '../providers/locale_provider.dart';
import 'continent_shapes.dart';

typedef ContinentTap = void Function(Continent continent);

/// Interactive world map with recognizable filled continent outlines.
class WorldMap extends StatefulWidget {
  const WorldMap({
    super.key,
    required this.onContinentSelected,
    this.selectedId,
  });

  final ContinentTap onContinentSelected;
  final String? selectedId;

  @override
  State<WorldMap> createState() => _WorldMapState();
}

class _WorldMapState extends State<WorldMap> {
  String? _pressedId;

  void _select(Continent continent) {
    setState(() => _pressedId = continent.id);
    HapticFeedback.lightImpact();
    widget.onContinentSelected(continent);
  }

  String? _hitContinentId(Offset local, Size mapSize) {
    final scaleX = mapSize.width / ContinentShapes.mapSize.width;
    final scaleY = mapSize.height / ContinentShapes.mapSize.height;
    final point = Offset(local.dx / scaleX, local.dy / scaleY);

    // Prefer small / overlapping continents first.
    const order = [
      'europe',
      'australia',
      'south_america',
      'africa',
      'north_america',
      'asia',
    ];

    for (final id in order) {
      final path = ContinentShapes.pathFor(id);
      if (path.contains(point)) return id;

      // Soft radius around centroid so labels / edges are easy to tap.
      final anchor = ContinentShapes.anchorFor(id);
      final dx = point.dx - anchor.dx;
      final dy = point.dy - anchor.dy;
      final radius = switch (id) {
        'europe' || 'australia' => 36.0,
        'africa' => 32.0,
        _ => 24.0,
      };
      if (dx * dx + dy * dy <= radius * radius) return id;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final l10n = context.watch<LocaleProvider>().l10n;

    return LayoutBuilder(
      builder: (context, constraints) {
        final mapAspect =
            ContinentShapes.mapSize.width / ContinentShapes.mapSize.height;
        var width = constraints.maxWidth;
        var height = width / mapAspect;
        if (height > constraints.maxHeight) {
          height = constraints.maxHeight;
          width = height * mapAspect;
        }
        final mapSize = Size(width, height);

        return Center(
          child: SizedBox(
            width: width,
            height: height,
            child: DecoratedBox(
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(28),
                gradient: const LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [
                    Color(0xFF81D4FA),
                    Color(0xFF4FC3F7),
                    Color(0xFF29B6F6),
                  ],
                ),
                boxShadow: [
                  BoxShadow(
                    color: Colors.blueGrey.withValues(alpha: 0.25),
                    blurRadius: 20,
                    offset: const Offset(0, 8),
                  ),
                ],
                border: Border.all(
                  color: Colors.white.withValues(alpha: 0.85),
                  width: 3,
                ),
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(25),
                child: GestureDetector(
                  behavior: HitTestBehavior.opaque,
                  onTapUp: (details) {
                    final id = _hitContinentId(details.localPosition, mapSize);
                    if (id == null) return;
                    _select(continents.firstWhere((c) => c.id == id));
                  },
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      CustomPaint(
                        painter: _WorldMapPainter(
                          highlightId: _pressedId ?? widget.selectedId,
                        ),
                      ),
                      for (final c in continents)
                        _ContinentLabel(
                          continent: c,
                          title: l10n.t(c.nameKey),
                          mapSize: mapSize,
                        ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}

class _ContinentLabel extends StatelessWidget {
  const _ContinentLabel({
    required this.continent,
    required this.title,
    required this.mapSize,
  });

  final Continent continent;
  final String title;
  final Size mapSize;

  @override
  Widget build(BuildContext context) {
    final a = ContinentShapes.anchorFor(continent.id);
    final x = a.dx / ContinentShapes.mapSize.width * mapSize.width;
    final y = a.dy / ContinentShapes.mapSize.height * mapSize.height;
    final fontSize = mapSize.width < 360 ? 10.0 : 12.0;

    return Positioned(
      left: x - 54,
      top: y - 14,
      width: 108,
      child: IgnorePointer(
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
          decoration: BoxDecoration(
            color: Colors.black.withValues(alpha: 0.22),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Text(
            title,
            textAlign: TextAlign.center,
            maxLines: 2,
            style: TextStyle(
              fontSize: fontSize,
              fontWeight: FontWeight.w900,
              height: 1.05,
              color: Colors.white,
              shadows: const [
                Shadow(
                  blurRadius: 4,
                  color: Colors.black54,
                  offset: Offset(0, 1),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _WorldMapPainter extends CustomPainter {
  _WorldMapPainter({this.highlightId});

  final String? highlightId;

  @override
  void paint(Canvas canvas, Size size) {
    final scaleX = size.width / ContinentShapes.mapSize.width;
    final scaleY = size.height / ContinentShapes.mapSize.height;
    canvas.save();
    canvas.scale(scaleX, scaleY);

    final grid = Paint()
      ..color = Colors.white.withValues(alpha: 0.12)
      ..strokeWidth = 1.2;
    for (var y = 50.0; y < 500; y += 50) {
      canvas.drawLine(Offset(0, y), Offset(1000, y), grid);
    }
    for (var x = 50.0; x < 1000; x += 50) {
      canvas.drawLine(Offset(x, 0), Offset(x, 500), grid);
    }

    const drawOrder = [
      'asia',
      'north_america',
      'africa',
      'south_america',
      'europe',
      'australia',
    ];

    for (final id in drawOrder) {
      final continent = continents.firstWhere((c) => c.id == id);
      final path = ContinentShapes.pathFor(id);
      final color = Color(continent.colorValue);
      final selected = id == highlightId;

      canvas.drawShadow(
        path,
        Colors.black.withValues(alpha: selected ? 0.4 : 0.2),
        selected ? 12 : 6,
        false,
      );

      canvas.drawPath(
        path,
        Paint()
          ..color = color
          ..style = PaintingStyle.fill,
      );

      canvas.drawPath(
        path,
        Paint()
          ..color = Colors.white.withValues(alpha: selected ? 1 : 0.75)
          ..style = PaintingStyle.stroke
          ..strokeWidth = selected ? 3.8 : 2.2
          ..strokeJoin = StrokeJoin.round,
      );
    }

    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _WorldMapPainter oldDelegate) =>
      oldDelegate.highlightId != highlightId;
}

/// Compact silhouette for chips / headers.
class ContinentSilhouette extends StatelessWidget {
  const ContinentSilhouette({
    super.key,
    required this.continentId,
    required this.color,
    this.size = 56,
  });

  final String continentId;
  final Color color;
  final double size;

  @override
  Widget build(BuildContext context) {
    return CustomPaint(
      size: Size(size, size * 0.72),
      painter: _SilhouettePainter(continentId: continentId, color: color),
    );
  }
}

class _SilhouettePainter extends CustomPainter {
  _SilhouettePainter({required this.continentId, required this.color});

  final String continentId;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final src = ContinentShapes.pathFor(continentId);
    final bounds = src.getBounds();
    if (bounds.isEmpty) return;

    final scale = (size.width / bounds.width < size.height / bounds.height)
        ? size.width / bounds.width * 0.9
        : size.height / bounds.height * 0.9;

    final dx = (size.width - bounds.width * scale) / 2 - bounds.left * scale;
    final dy = (size.height - bounds.height * scale) / 2 - bounds.top * scale;

    canvas.save();
    canvas.translate(dx, dy);
    canvas.scale(scale);
    canvas.drawPath(src, Paint()..color = color);
    canvas.drawPath(
      src,
      Paint()
        ..color = Colors.white.withValues(alpha: 0.75)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2 / scale,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _SilhouettePainter oldDelegate) =>
      oldDelegate.continentId != continentId || oldDelegate.color != color;
}
