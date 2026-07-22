import re
from pathlib import Path

text = Path("lib/widgets/continent_shapes.dart").read_text(encoding="utf-8")


def extract(name: str):
    m = re.search(
        rf"static Path _{name}\(\) => _rings\(const \[(.*?)\]\);", text, re.S
    )
    if not m:
        return []
    body = m.group(1)
    rings = []
    for rm in re.finditer(r"\[((?:Offset\([^\)]+\),?\s*)+)\]", body):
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


for name in [
    "europe",
    "africa",
    "asia",
    "northAmerica",
    "southAmerica",
    "australia",
]:
    rings = extract(name)
    print(name, "rings", len(rings), "pts", sum(len(r) for r in rings))

tests = [
    (530, 110),
    (505, 130),
    (550, 120),
    (535, 250),
    (520, 220),
    (550, 300),
    (600, 150),
    (580, 200),
]
for x, y in tests:
    e = any_contains(extract("europe"), x, y)
    a = any_contains(extract("africa"), x, y)
    s = any_contains(extract("asia"), x, y)
    print(f"({x},{y}) europe={e} africa={a} asia={s}")
