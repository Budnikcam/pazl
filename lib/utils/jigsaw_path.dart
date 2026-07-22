import 'dart:math' as math;
import 'dart:ui';

/// Edge type for one side of a jigsaw piece.
/// `1` = tab (knob out), `-1` = blank (socket in), `0` = flat outer edge.
class JigsawEdges {
  const JigsawEdges({
    required this.top,
    required this.right,
    required this.bottom,
    required this.left,
  });

  final int top;
  final int right;
  final int bottom;
  final int left;

  @override
  bool operator ==(Object other) =>
      other is JigsawEdges &&
      other.top == top &&
      other.right == right &&
      other.bottom == bottom &&
      other.left == left;

  @override
  int get hashCode => Object.hash(top, right, bottom, left);

  /// Irregular classic interlocking pattern (not a simple checkerboard).
  static JigsawEdges forPiece({
    required int col,
    required int row,
    required int cols,
    required int rows,
  }) {
    // Vertical seams: between col and col+1 for each row.
    // Seeded pattern → varied “locks” kids can feel.
    int vSeam(int c, int r) {
      // 1 means left piece has outward tab on its right edge.
      final seed = (c * 3 + r * 5 + (c + r) * 2) % 4;
      return seed == 0 || seed == 3 ? 1 : -1;
    }

    // Horizontal seams: between row and row+1 for each col.
    int hSeam(int c, int r) {
      final seed = (c * 7 + r * 2 + c * r) % 4;
      return seed == 1 || seed == 2 ? 1 : -1;
    }

    final right = col >= cols - 1 ? 0 : vSeam(col, row);
    final left = col <= 0 ? 0 : -vSeam(col - 1, row);
    final bottom = row >= rows - 1 ? 0 : hSeam(col, row);
    final top = row <= 0 ? 0 : -hSeam(col, row - 1);

    return JigsawEdges(
      top: top,
      right: right,
      bottom: bottom,
      left: left,
    );
  }
}

/// Builds a classic interlocking jigsaw outline with rounder bulb knobs.
Path buildJigsawPath({
  required Size coreSize,
  required JigsawEdges edges,
  required double tabSize,
  Offset origin = Offset.zero,
}) {
  final w = coreSize.width;
  final h = coreSize.height;
  final ox = origin.dx;
  final oy = origin.dy;
  final tab = tabSize;

  final path = Path();
  path.moveTo(ox, oy);

  _edge(
    path,
    start: Offset(ox, oy),
    end: Offset(ox + w, oy),
    outward: const Offset(0, -1),
    type: edges.top,
    tab: tab,
  );
  _edge(
    path,
    start: Offset(ox + w, oy),
    end: Offset(ox + w, oy + h),
    outward: const Offset(1, 0),
    type: edges.right,
    tab: tab,
  );
  _edge(
    path,
    start: Offset(ox + w, oy + h),
    end: Offset(ox, oy + h),
    outward: const Offset(0, 1),
    type: edges.bottom,
    tab: tab,
  );
  _edge(
    path,
    start: Offset(ox, oy + h),
    end: Offset(ox, oy),
    outward: const Offset(-1, 0),
    type: edges.left,
    tab: tab,
  );
  path.close();
  return path;
}

void _edge(
  Path path, {
  required Offset start,
  required Offset end,
  required Offset outward,
  required int type,
  required double tab,
}) {
  final along = end - start;
  final length = along.distance;
  if (length == 0) return;
  final dir = along / length;
  final normal = outward;

  if (type == 0) {
    path.lineTo(end.dx, end.dy);
    return;
  }

  // Narrower neck + rounder bulb = clearer classic “замочек”.
  final neck = math.min(tab * 0.52, length * 0.16);
  final mid = start + dir * (length * 0.5);
  final a = mid - dir * neck;
  final b = mid + dir * neck;
  final sign = type.toDouble();
  final bump = normal * (tab * 0.95 * sign);

  path.lineTo(a.dx, a.dy);

  // Shoulder into the neck.
  final shoulder = a + normal * (tab * 0.08 * sign);
  path.lineTo(shoulder.dx, shoulder.dy);

  // Round bulb with two cubics (almost circular head).
  final tip = mid + bump;
  final c1 = shoulder + normal * (tab * 0.35 * sign) - dir * (neck * 0.15);
  final c2 = tip - dir * (neck * 0.85);
  path.cubicTo(c1.dx, c1.dy, c2.dx, c2.dy, tip.dx, tip.dy);

  final shoulder2 = b + normal * (tab * 0.08 * sign);
  final c3 = tip + dir * (neck * 0.85);
  final c4 = shoulder2 + normal * (tab * 0.35 * sign) + dir * (neck * 0.15);
  path.cubicTo(c3.dx, c3.dy, c4.dx, c4.dy, shoulder2.dx, shoulder2.dy);

  path.lineTo(b.dx, b.dy);
  path.lineTo(end.dx, end.dy);
}

/// How much padding a piece widget needs around the core cell for tabs.
double jigsawPadding(double coreSize) => coreSize * 0.26;
