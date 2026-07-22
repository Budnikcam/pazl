"""Generate lib/widgets/continent_shapes.dart from projected JSON."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tool" / "continents_projected.json"
OUT = ROOT / "lib" / "widgets" / "continent_shapes.dart"
ORDER = [
    "north_america",
    "south_america",
    "europe",
    "africa",
    "asia",
    "australia",
]


def main() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    lines: list[str] = [
        "import 'dart:ui';",
        "",
        "import 'package:flutter/material.dart';",
        "",
        "/// Real continent outlines from Natural Earth 110m (simplified).",
        "class ContinentShapes {",
        "  ContinentShapes._();",
        "",
        "  static const Size mapSize = Size(1000, 500);",
        "",
        "  static Path pathFor(String continentId) {",
        "    switch (continentId) {",
    ]
    def method_name(cid: str) -> str:
        parts = cid.split("_")
        return parts[0] + "".join(p.title() for p in parts[1:])

    for cid in ORDER:
        lines += [f"      case '{cid}':", f"        return _{method_name(cid)}();"]
    lines += [
        "      default:",
        "        return Path();",
        "    }",
        "  }",
        "",
        "  static Path _rings(List<List<Offset>> rings) {",
        "    final path = Path();",
        "    for (final ring in rings) {",
        "      if (ring.isEmpty) continue;",
        "      path.moveTo(ring.first.dx, ring.first.dy);",
        "      for (var i = 1; i < ring.length; i++) {",
        "        path.lineTo(ring[i].dx, ring[i].dy);",
        "      }",
        "      path.close();",
        "    }",
        "    return path;",
        "  }",
        "",
    ]

    for cid in ORDER:
        rings = data[cid]
        lines.append(f"  static Path _{method_name(cid)}() => _rings(const [")
        for ring in rings:
            pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
            pts_s = ", ".join(f"Offset({x}, {y})" for x, y in pts)
            lines.append(f"        [{pts_s}],")
        lines.append("      ]);")
        lines.append("")

    lines.append("}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
