"""Recompute continent shapes + label anchors (centroids inside polygons)."""

from __future__ import annotations

import json
import math
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "tool" / "continents_projected.json"
OUT_DART = ROOT / "lib" / "widgets" / "continent_shapes.dart"

W, H = 1000, 500
LAT_MAX, LAT_MIN = 85, -60
ORDER = [
    "north_america",
    "south_america",
    "europe",
    "africa",
    "asia",
    "australia",
]
CMAP = {
    "North America": "north_america",
    "South America": "south_america",
    "Europe": "europe",
    "Africa": "africa",
    "Asia": "asia",
    "Oceania": "australia",
}


def project(lon: float, lat: float) -> tuple[float, float]:
    x = (lon + 180) / 360 * W
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * H
    return (round(x, 2), round(y, 2))


def ring_area(ring: list[tuple[float, float]]) -> float:
    a = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def centroid(ring: list[tuple[float, float]]) -> tuple[float, float]:
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    a = 0.0
    cx = 0.0
    cy = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        cross = x1 * y2 - x2 * y1
        a += cross
        cx += (x1 + x2) * cross
        cy += (y1 + y2) * cross
    a *= 0.5
    if abs(a) < 1e-6:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (sum(xs) / len(xs), sum(ys) / len(ys))
    return (cx / (6 * a), cy / (6 * a))


def simplify(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    if len(pts) < 3:
        return pts

    def rdp(points, epsilon):
        if len(points) < 3:
            return points
        start, end = points[0], points[-1]

        def dist(p):
            (x1, y1), (x2, y2) = start, end
            if x1 == x2 and y1 == y2:
                return math.hypot(p[0] - x1, p[1] - y1)
            num = abs((y2 - y1) * p[0] - (x2 - x1) * p[1] + x2 * y1 - y2 * x1)
            den = math.hypot(y2 - y1, x2 - x1) or 1.0
            return num / den

        dmax, idx = -1.0, 0
        for i in range(1, len(points) - 1):
            d = dist(points[i])
            if d > dmax:
                dmax, idx = d, i
        if dmax > epsilon:
            left = rdp(points[: idx + 1], epsilon)
            right = rdp(points[idx:], epsilon)
            return left[:-1] + right
        return [start, end]

    closed = pts[0] == pts[-1]
    core = pts[:-1] if closed else pts
    out = rdp(core, tol)
    if closed and out[0] != out[-1]:
        out = out + [out[0]]
    return out


def fetch_geojson() -> dict:
    url = (
        "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
        "master/geojson/ne_110m_admin_0_countries.geojson"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "AnimalPuzzle/1.0"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.loads(resp.read().decode())


def collect_rings(data: dict) -> dict[str, list]:
    rings: dict[str, list] = defaultdict(list)

    def add(cid, coords, typ):
        if typ == "Polygon":
            rings[cid].append(coords[0])
        elif typ == "MultiPolygon":
            for poly in coords:
                rings[cid].append(poly[0])

    for f in data["features"]:
        cont = f["properties"].get("CONTINENT")
        if cont not in CMAP:
            continue
        g = f["geometry"]
        if not g:
            continue
        add(CMAP[cont], g["coordinates"], g["type"])
    return rings


def process(rings_raw: dict[str, list]) -> tuple[dict, dict]:
    out: dict[str, list] = {}
    anchors: dict[str, tuple[float, float]] = {}

    for cid, rs in rings_raw.items():
        projected = []
        for ring in rs:
            pts = [project(lon, lat) for lon, lat in ring]
            pts = [p for p in pts if -50 <= p[0] <= W + 50 and -50 <= p[1] <= H + 50]
            if len(pts) < 4:
                continue
            tol = 1.3 if cid == "europe" else 2.0
            pts = simplify(pts, tol=tol)
            if len(pts) < 4:
                continue
            projected.append(pts)

        def keep(pts, pred):
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            return pred(sum(xs) / len(xs), sum(ys) / len(ys), ring_area(pts))

        if cid == "australia":
            projected = [
                p
                for p in projected
                if keep(p, lambda cx, cy, a: 700 < cx < 980 and 280 < cy < 480)
            ]
            projected = sorted(projected, key=ring_area, reverse=True)[:1]
        elif cid == "europe":
            # Keep western/central Europe; drop tiny islands.
            projected = [
                p
                for p in projected
                if keep(p, lambda cx, cy, a: 450 < cx < 620 and 40 < cy < 220 and a > 120)
            ]
            projected = sorted(projected, key=ring_area, reverse=True)[:8]
        elif cid == "africa":
            projected = sorted(projected, key=ring_area, reverse=True)[:4]
        elif cid == "asia":
            # Prefer mainland Asia east of Europe core to reduce overlap confusion.
            projected = sorted(projected, key=ring_area, reverse=True)[:10]
        elif cid == "north_america":
            projected = sorted(projected, key=ring_area, reverse=True)[:5]
        elif cid == "south_america":
            projected = sorted(projected, key=ring_area, reverse=True)[:2]

        out[cid] = projected
        if projected:
            # Anchor = centroid of largest ring
            big = max(projected, key=ring_area)
            anchors[cid] = centroid(big)
        print(cid, "rings", len(projected), "anchor", anchors.get(cid))

    return out, anchors


def write_dart(data: dict, anchors: dict) -> None:
    def method_name(cid: str) -> str:
        parts = cid.split("_")
        return parts[0] + "".join(p.title() for p in parts[1:])

    lines = [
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
    for cid in ORDER:
        lines += [f"      case '{cid}':", f"        return _{method_name(cid)}();"]
    lines += [
        "      default:",
        "        return Path();",
        "    }",
        "  }",
        "",
        "  /// Label / tap-friendly point inside each continent.",
        "  static Offset anchorFor(String continentId) {",
        "    switch (continentId) {",
    ]
    for cid in ORDER:
        x, y = anchors[cid]
        lines += [
            f"      case '{cid}':",
            f"        return const Offset({x:.2f}, {y:.2f});",
        ]
    lines += [
        "      default:",
        "        return const Offset(500, 250);",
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
    OUT_DART.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", OUT_DART)


def main() -> None:
    raw = collect_rings(fetch_geojson())
    data, anchors = process(raw)
    OUT_JSON.write_text(json.dumps({"rings": data, "anchors": anchors}), encoding="utf-8")
    write_dart(data, anchors)


if __name__ == "__main__":
    main()
