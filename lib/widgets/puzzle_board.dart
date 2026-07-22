import 'package:flutter/material.dart';

import '../utils/jigsaw_path.dart';
import 'puzzle_piece.dart';

typedef PiecePlacedCallback = void Function(int pieceIndex);

/// Square puzzle board so animal photos (1:1) are not stretched.
/// Grid is still 4×3 = 12 interlocking jigsaw pieces.
class PuzzleBoard extends StatelessWidget {
  const PuzzleBoard({
    super.key,
    required this.image,
    required this.placed,
    required this.onPiecePlaced,
    this.cols = 4,
    this.rows = 3,
  });

  final ImageProvider image;
  final Set<int> placed;
  final PiecePlacedCallback onPiecePlaced;
  final int cols;
  final int rows;

  int get totalPieces => cols * rows;

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      // Match square animal photos — full animal stays undistorted.
      aspectRatio: 1,
      child: LayoutBuilder(
        builder: (context, constraints) {
          final boardW = constraints.maxWidth;
          final boardH = constraints.maxHeight;
          final cellW = boardW / cols;
          final cellH = boardH / rows;
          final tab = jigsawPadding(cellW < cellH ? cellW : cellH);

          return Container(
            decoration: BoxDecoration(
              color: const Color(0xFFFFF8E7),
              borderRadius: BorderRadius.circular(22),
              border: Border.all(
                color: const Color(0xFF8D6E63),
                width: 3,
              ),
              boxShadow: [
                BoxShadow(
                  color: Colors.brown.withValues(alpha: 0.15),
                  blurRadius: 12,
                  offset: const Offset(0, 4),
                ),
              ],
            ),
            // Leave room so jigsaw tabs are not clipped by the rounded frame.
            child: Padding(
              padding: EdgeInsets.all(tab * 0.35),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(14),
                child: LayoutBuilder(
                  builder: (context, inner) {
                    final w = inner.maxWidth;
                    final h = inner.maxHeight;
                    final cw = w / cols;
                    final ch = h / rows;
                    final t = jigsawPadding(cw < ch ? cw : ch);

                    return Stack(
                      clipBehavior: Clip.none,
                      children: [
                        // Soft full-image guide — animal fully visible.
                        Positioned.fill(
                          child: Opacity(
                            opacity: 0.14,
                            child: Image(
                              image: image,
                              fit: BoxFit.fill,
                            ),
                          ),
                        ),
                        for (var i = 0; i < totalPieces; i++)
                          if (!placed.contains(i))
                            _buildSlot(i, cw, ch, t),
                        for (var i = 0; i < totalPieces; i++)
                          if (placed.contains(i))
                            _buildPlaced(i, cw, ch, t),
                      ],
                    );
                  },
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildSlot(int index, double cellW, double cellH, double tab) {
    final col = index % cols;
    final row = index ~/ cols;
    final edges = JigsawEdges.forPiece(
      col: col,
      row: row,
      cols: cols,
      rows: rows,
    );
    final core = Size(cellW, cellH);

    return Positioned(
      left: col * cellW - tab,
      top: row * cellH - tab,
      width: cellW + tab * 2,
      height: cellH + tab * 2,
      child: DragTarget<int>(
        onWillAcceptWithDetails: (details) => details.data == index,
        onAcceptWithDetails: (details) {
          if (details.data == index) {
            onPiecePlaced(index);
          }
        },
        builder: (context, candidate, rejected) {
          final highlight = candidate.isNotEmpty;
          return CustomPaint(
            painter: _SlotPainter(
              edges: edges,
              coreSize: core,
              tabSize: tab,
              origin: Offset(tab, tab),
              highlight: highlight,
            ),
          );
        },
      ),
    );
  }

  Widget _buildPlaced(int index, double cellW, double cellH, double tab) {
    final col = index % cols;
    final row = index ~/ cols;
    final edges = JigsawEdges.forPiece(
      col: col,
      row: row,
      cols: cols,
      rows: rows,
    );
    final core = Size(cellW, cellH);
    final totalW = cellW + tab * 2;
    final totalH = cellH + tab * 2;

    return Positioned(
      left: col * cellW - tab,
      top: row * cellH - tab,
      width: totalW,
      height: totalH,
      child: ClipPath(
        clipper: JigsawClipper(
          edges: edges,
          coreSize: core,
          tabSize: tab,
          origin: Offset(tab, tab),
        ),
        child: Stack(
          children: [
            Positioned(
              left: tab - col * cellW,
              top: tab - row * cellH,
              width: cols * cellW,
              height: rows * cellH,
              child: Image(
                image: image,
                fit: BoxFit.fill,
                width: cols * cellW,
                height: rows * cellH,
              ),
            ),
            CustomPaint(
              size: Size(totalW, totalH),
              painter: _JigsawBoardOutlinePainter(
                edges: edges,
                coreSize: core,
                tabSize: tab,
                origin: Offset(tab, tab),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SlotPainter extends CustomPainter {
  _SlotPainter({
    required this.edges,
    required this.coreSize,
    required this.tabSize,
    required this.origin,
    required this.highlight,
  });

  final JigsawEdges edges;
  final Size coreSize;
  final double tabSize;
  final Offset origin;
  final bool highlight;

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
        ..color = highlight
            ? const Color(0xFFC8E6C9).withValues(alpha: 0.6)
            : Colors.white.withValues(alpha: 0.32),
    );
    canvas.drawPath(
      path,
      Paint()
        ..color = highlight ? const Color(0xFF66BB6A) : const Color(0xFFA1887F)
        ..style = PaintingStyle.stroke
        ..strokeWidth = highlight ? 3 : 1.8,
    );
  }

  @override
  bool shouldRepaint(covariant _SlotPainter oldDelegate) =>
      oldDelegate.highlight != highlight || oldDelegate.edges != edges;
}

class _JigsawBoardOutlinePainter extends CustomPainter {
  _JigsawBoardOutlinePainter({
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
        ..color = Colors.white.withValues(alpha: 0.75)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6,
    );
  }

  @override
  bool shouldRepaint(covariant _JigsawBoardOutlinePainter oldDelegate) => false;
}
