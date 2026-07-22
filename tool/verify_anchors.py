import json
import re
from pathlib import Path

text = Path("lib/widgets/continent_shapes.dart").read_text(encoding="utf-8")
meta = json.loads(Path("tool/continents_projected.json").read_text(encoding="utf-8"))
anchors = {k: tuple(v) for k, v in meta["anchors"].items()}


def extract(name: str):
    m = re.search(
        rf"static Path _{name}\(\) => _rings\(const \[(.*?)\]\);", text, re.S
    )
    rings = []
    for rm in re.finditer(r"\[((?:Offset\([^\)]+\),?\s*)+)\]", m.group(1)):
        pts = re.findall(r"Offset\(([-\d.]+),\s*([-\d.]+)\)", rm.group(1))
        ring = [(float(x), float(y)) for x, y in pts]
        if len(ring) >= 3:
            rings.append(ring)
    return rings


def contains(ring, x, y):
    n = len(ring)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def any_contains(rings, x, y):
    return any(contains(r, x, y) for r in rings)


names = {
    "europe": "europe",
    "africa": "africa",
    "asia": "asia",
    "north_america": "northAmerica",
    "south_america": "southAmerica",
    "australia": "australia",
}
for cid, method in names.items():
    x, y = anchors[cid]
    ok = any_contains(extract(method), x, y)
    print(f"{cid}: anchor=({x:.1f},{y:.1f}) inside={ok}")
