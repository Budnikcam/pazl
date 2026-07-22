import 'package:flutter/material.dart';

import '../utils/jigsaw_path.dart';

/// A single jigsaw puzzle tile for the tray / drag feedback.
///
/// [coreWidth]/[coreHeight] must match the board cell aspect so the
/// cropped animal fragment aligns with the board.
class PuzzlePiece extends StatelessWidget {
  const PuzzlePiece({
    super.key,
    required this.image,
    required this.pieceIndex,
    required this.cols,
    required this.rows,
    required this.coreWidth,
    required this.coreHeight,
    this.dimmed = false,
  });

  final ImageProvider image;
  final int pieceIndex;
  final int cols;
  final int rows;
  final double coreWidth;
  final double coreHeight;
  final bool dimmed;

  @override
  Widget build(BuildContext context) {
    final col = pieceIndex % cols;
    final row = pieceIndex ~/ cols;
    final edges = JigsawEdges.forPiece(
      col: col,
      row: row,
      cols: cols,
      rows: rows,
    );
    final tab = jigsawPadding(
      coreWidth < coreHeight ? coreWidth : coreHeight,
    );
    final totalW = coreWidth + tab * 2;
    final totalH = coreHeight + tab * 2;

    return Opacity(
      opacity: dimmed ? 0.35 : 1,
      child: SizedBox(
        width: totalW,
        height: totalH,
        child: CustomPaint(
          painter: _JigsawShadowPainter(
            edges: edges,
            coreSize: Size(coreWidth, coreHeight),
            tabSize: tab,
            origin: Offset(tab, tab),
          ),
          child: ClipPath(
            clipper: JigsawClipper(
              edges: edges,
              coreSize: Size(coreWidth, coreHeight),
              tabSize: tab,
              origin: Offset(tab, tab),
            ),
            child: Stack(
              clipBehavior: Clip.hardEdge,
              children: [
                Positioned(
                  left: tab - col * coreWidth,
                  top: tab - row * coreHeight,
                  width: cols * coreWidth,
                  height: rows * coreHeight,
                  child: Image(
                    image: image,
                    fit: BoxFit.fill,
                    width: cols * coreWidth,
                    height: rows * coreHeight,
                  ),
                ),
                CustomPaint(
                  size: Size(totalW, totalH),
                  painter: _JigsawOutlinePainter(
                    edges: edges,
                    coreSize: Size(coreWidth, coreHeight),
                    tabSize: tab,
                    origin: Offset(tab, tab),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class JigsawClipper extends CustomClipper<Path> {
  JigsawClipper({
    required this.edges,
    required this.coreSize,
    required this.tabSize,
    required this.origin,
  });

  final JigsawEdges edges;
  final Size coreSize;
  final double tabSize;
  final Offset origin;

  @override
  Path getClip(Size size) {
    return buildJigsawPath(
      coreSize: coreSize,
      edges: edges,
      tabSize: tabSize,
      origin: origin,
    );
  }

  @override
  bool shouldReclip(covariant JigsawClipper oldClipper) {
    return oldClipper.edges != edges ||
        oldClipper.coreSize != coreSize ||
        oldClipper.tabSize != tabSize ||
        oldClipper.origin != origin;
  }
}

class _JigsawOutlinePainter extends CustomPainter {
  _JigsawOutlinePainter({
    required this.edges,
    required this.coreSize,
    required this.tabSize,
    required this.origin,
  });

  final JigsawEdges edges;
  final Size coreSize;
  final double tabSize;
  final Offset origin;

  @override
  void paint(Canvas canvas, Size size) {
    final path = buildJigsawPath(
      coreSize: coreSize,
      edges: edges,
      tabSize: tabSize,
      origin: origin,
    );
    canvas.drawPath(
      path,
      Paint()
        ..color = Colors.white.withValues(alpha: 0.9)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.4,
    );
    canvas.drawPath(
      path,
      Paint()
        ..color = const Color(0xFF5D4037).withValues(alpha: 0.4)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2,
    );
  }

  @override
  bool shouldRepaint(covariant _JigsawOutlinePainter oldDelegate) =>
      oldDelegate.edges != edges ||
      oldDelegate.coreSize != coreSize ||
      oldDelegate.tabSize != tabSize;
}

class _JigsawShadowPainter extends CustomPainter {
  _JigsawShadowPainter({
    required this.edges,
    required this.coreSize,
    required this.tabSize,
    required this.origin,
  });

  final JigsawEdges edges;
  final Size coreSize;
  final double tabSize;
  final Offset origin;

  @override
  void paint(Canvas canvas, Size size) {
    final path = buildJigsawPath(
      coreSize: coreSize,
      edges: edges,
      tabSize: tabSize,
      origin: origin,
    );
    canvas.drawPath(
      path,
      Paint()
        ..color = Colors.black.withValues(alpha: 0.18)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3),
    );
  }

  @override
  bool shouldRepaint(covariant _JigsawShadowPainter oldDelegate) => false;
}
