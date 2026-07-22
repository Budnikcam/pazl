"""Fetch full-body animal photos via iNaturalist research-grade observations."""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "animals"
UA = "GEOPazl/2.2 (kids educational puzzle; offline assets)"
SIZE = 1024
MARGIN = 0.09

# Prefer species that yield clear full-body field photos.
TAXON: dict[str, str] = {
    "australia_kangaroo": "Macropus rufus",
    "europe_squirrel": "Sciurus vulgaris",
    "south_america_llama": "Lama glama",
    "europe_wolf": "Canis lupus",
    "south_america_anteater": "Myrmecophaga tridactyla",
    "australia_quokka": "Setonix brachyurus",
    "south_america_sloth": "Bradypus variegatus",
    "asia_snow_leopard": "Panthera uncia",
    "europe_mink": "Neogale vison",
    "north_america_cougar": "Puma concolor",
    "north_america_deer": "Odocoileus virginianus",
    "africa_hippopotamus": "Hippopotamus amphibius",
}


def http_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def taxon_id(name: str) -> int | None:
    url = "https://api.inaturalist.org/v1/taxa?" + urllib.parse.urlencode(
        {"q": name, "rank": "species", "per_page": 5}
    )
    data = http_json(url)
    results = data.get("results") or []
    for r in results:
        if (r.get("name") or "").lower() == name.lower():
            return int(r["id"])
    if results:
        return int(results[0]["id"])
    return None


def observation_photos(tid: int, limit: int = 20) -> list[str]:
    url = "https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(
        {
            "taxon_id": tid,
            "photos": "true",
            "quality_grade": "research",
            "per_page": limit,
            "order_by": "votes",
            "photo_license": "cc0,cc-by,cc-by-nc,cc-by-sa",
        }
    )
    data = http_json(url)
    urls: list[str] = []
    for obs in data.get("results") or []:
        for photo in obs.get("photos") or []:
            # Prefer large / original
            u = (
                photo.get("url")
                or ""
            )
            if not u:
                continue
            # iNat thumb URLs end with square.jpg — upgrade size
            for size in ("original", "large", "medium"):
                candidate = u.replace("square", size).replace("small", size)
                if candidate not in urls:
                    urls.append(candidate)
                    break
    return urls


def fit_full(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(1.06)
    img = ImageEnhance.Contrast(img).enhance(1.04)
    bg = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(34))
    bg = ImageEnhance.Brightness(bg).enhance(0.9)
    avail = int(SIZE * (1.0 - 2 * MARGIN))
    w, h = img.size
    scale = min(avail / w, avail / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = bg.copy()
    canvas.paste(resized, ((SIZE - nw) // 2, (SIZE - nh) // 2))
    return canvas


def score_full_body(img: Image.Image) -> float:
    """Heuristic: prefer colorful, not tiny subjects, landscape/portrait ok."""
    w, h = img.size
    if min(w, h) < 400:
        return -1
    small = img.resize((48, 48))
    px = list(small.getdata())
    spreads = [max(p) - min(p) for p in px[::3]]
    colorfulness = sum(spreads) / max(1, len(spreads))
    # Prefer mid aspect (not ultra panoramic maps)
    aspect = max(w / h, h / w)
    if aspect > 2.8:
        return -1
    return colorfulness - aspect * 2


def load_best(key: str, species: str) -> Image.Image | None:
    print(f"  taxon lookup: {species}")
    tid = taxon_id(species)
    if tid is None:
        print("  no taxon")
        return None
    time.sleep(1.2)
    urls = observation_photos(tid)
    print(f"  candidates: {len(urls)}")
    best: Image.Image | None = None
    best_score = -999.0
    for i, url in enumerate(urls[:12]):
        try:
            raw = http_bytes(url)
            if len(raw) < 40000:
                continue
            tmp = OUT / "_inat.bin"
            tmp.write_bytes(raw)
            im = Image.open(tmp).convert("RGB")
            tmp.unlink(missing_ok=True)
            sc = score_full_body(im)
            print(f"    [{i}] {im.size} score={sc:.1f}")
            if sc > best_score:
                best_score = sc
                best = im
            if best_score > 40:
                break
        except Exception as e:  # noqa: BLE001
            print(f"    fail {e}")
        time.sleep(0.8)
    return best


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fails = []
    for i, (key, species) in enumerate(TAXON.items()):
        print(f"[{i+1}/{len(TAXON)}] {key}")
        im = load_best(key, species)
        if im is None:
            fails.append(key)
            continue
        out = fit_full(im)
        path = OUT / f"{key}.png"
        out.save(path, format="PNG", optimize=True)
        print(f"  saved {path.stat().st_size // 1024} KB")
        time.sleep(1.0)
    print("Failed:", fails)
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
