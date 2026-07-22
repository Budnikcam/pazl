"""Fix remaining bad animal assets with slower Commons fetches + strict filters."""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "animals"
UA = "GEOPazl/2.1 (kids educational; fixing full-body animal photos)"
SIZE = 1024
MARGIN = 0.09

# Only animals that still need a real full-body photo.
FIX: dict[str, list[str]] = {
    "australia_kangaroo": [
        "Macropus rufus - Cincinnati Zoo - 1.jpg",
        "Red kangaroo at the Melbourne Zoo.jpg",
        "Eastern Grey Kangaroo.jpg",
        "Macropus giganteus - Melbourne Zoo 01.jpg",
        "Kangaroo (PSF).png",  # may be drawing - filtered later
    ],
    "africa_hippopotamus": [
        "Hippopotamus amphibius, Kruger Park.jpg",
        "Hippo pod (Hippopotamus amphibius) (29658888594).jpg",
        "Hippopotamus in Botswana.jpg",
        "Nilpferd Hippopotamus amphibius.jpg",
        "Hippopotamus amphibius -San Diego Zoo-8a.jpg",
    ],
    "europe_squirrel": [
        "Sciurus vulgaris Helsinki 02.JPG",
        "Eichhoernchen Duesseldorf Hofgarten.jpg",
        "Red squirrel (Sciurus vulgaris) 2.jpg",
        "Sciurus vulgaris LC0119.jpg",
        "Eichhörnchen (Sciurus vulgaris).jpg",
    ],
    "south_america_llama": [
        "Lama glama 001.jpg",
        "Llama at Machu Picchu.jpg",
        "Llama (PSF).png",
        "Guanaco llama.jpg",
        "Lama guanicoe.jpg",
    ],
    "south_america_sloth": [
        "Bradypus variegatus - Costa Rica.jpg",
        "Three-toed-sloth.jpg",
        "Hoffmann's two-toed sloth.jpg",
        "Choloepus hoffmanni.jpg",
        "Brown-throated three-toed sloth.jpg",
    ],
    "asia_snow_leopard": [
        "Snow leopard portrait.jpg",
        "Uncia uncia in Zoo.jpg",
        "Panthera uncia snow leopard.jpg",
        "Schneeleopard.jpg",
    ],
    "europe_mink": [
        "American mink in snow.jpg",
        "Neovison vison 2.jpg",
        "Mustela lutreola.jpg",
    ],
    "europe_wolf": [
        "Canis lupus lupus Czech Republic.jpg",
        "Eurasian wolf.jpg",
        "Gray wolf in woods.jpg",
    ],
    "north_america_deer": [
        "White-tailed Deer.jpg",
        "Odocoileus virginianus male.jpg",
        "Whitetail buck.jpg",
    ],
    "north_america_cougar": [
        "Puma concolor (Cougar).jpg",
        "Mountain lion standing.jpg",
        "Cougar Puma concolor.jpg",
    ],
    "south_america_anteater": [
        "Giant anteater walking.jpg",
        "Myrmecophaga tridactyla Zoo.jpg",
        "Tamandua.jpg",
    ],
    "africa_lion": [
        "Panthera leo - male standing.jpg",
        "Lion male standing Namibia.jpg",
        "African lion standing.jpg",
    ],
    "australia_quokka": [
        "Quokka on Rottnest Island.jpg",
        "Setonix brachyurus Rottnest.jpg",
        "Quokka standing.jpg",
    ],
    "asia_moose": [
        "Alces alces cow.jpg",
        "Moose cow Alaska.jpg",
        "Elk Alces alces.jpg",
    ],
}

SEARCH: dict[str, str] = {
    "australia_kangaroo": "Macropus rufus photo kangaroo zoo",
    "africa_hippopotamus": "Hippopotamus amphibius photo water",
    "europe_squirrel": "Sciurus vulgaris photo tree",
    "south_america_llama": "Lama glama photo standing",
    "south_america_sloth": "Bradypus variegatus photo tree",
    "asia_snow_leopard": "Panthera uncia photo full",
    "europe_mink": "Neovison vison photo",
    "europe_wolf": "Canis lupus photo standing forest",
    "north_america_deer": "Odocoileus virginianus buck photo",
    "north_america_cougar": "Puma concolor photo standing",
    "south_america_anteater": "Myrmecophaga tridactyla photo walking",
    "africa_lion": "Panthera leo male standing photo",
    "australia_quokka": "Setonix brachyurus photo standing",
    "asia_moose": "Alces alces photo standing",
}

BAD = (
    "map",
    "range",
    "distribution",
    "skeleton",
    "skull",
    "fossil",
    "logo",
    "diagram",
    "drawing",
    "engraving",
    "illustration",
    "painting",
    "stamp",
    "coin",
    "bill",
    "banknote",
    "currency",
    "flag",
    "psf",
    "svg",
    "location",
    "truck",
    "vehicle",
    "obverse",
    "reverse",
)


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def fetch_filepath(name: str) -> Image.Image | None:
    low = name.lower()
    if any(b in low for b in BAD):
        print(f"    skip bad title: {name}")
        return None
    url = (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        + urllib.parse.quote(name.replace(" ", "_"))
        + f"?width={SIZE * 2}"
    )
    try:
        raw = http_bytes(url)
        if len(raw) < 50000:
            return None
        tmp = OUT / "_fix.bin"
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        tmp.unlink(missing_ok=True)
        if min(im.size) < 350:
            return None
        # Reject near-monochrome engravings (low color variance).
        small = im.resize((64, 64))
        pixels = list(small.getdata())
        # average channel spread
        spreads = []
        for r, g, b in pixels[::4]:
            spreads.append(max(r, g, b) - min(r, g, b))
        avg_spread = sum(spreads) / max(1, len(spreads))
        if avg_spread < 12:
            print(f"    reject mono/engraving: {name} spread={avg_spread:.1f}")
            return None
        return im
    except Exception as e:  # noqa: BLE001
        print(f"    fail {name}: {e}")
        return None


def search_commons(query: str, limit: int = 12) -> list[str]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": str(SIZE * 2),
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        data = json.loads(http_bytes(url).decode("utf-8", errors="ignore"))
    except Exception as e:  # noqa: BLE001
        print(f"    search fail: {e}")
        return []
    titles = []
    for page in (data.get("query", {}).get("pages") or {}).values():
        title = page.get("title", "")
        if not title.startswith("File:"):
            continue
        name = title[5:]
        if any(b in name.lower() for b in BAD):
            continue
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        mime = (infos[0].get("mime") or "").lower()
        if not mime.startswith("image/") or "svg" in mime:
            continue
        if (infos[0].get("size") or 0) < 90000:
            continue
        titles.append(name)
    return titles


def fit_full(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(1.07)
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


def load(key: str) -> Image.Image | None:
    for name in FIX.get(key, []):
        print(f"    try: {name}")
        im = fetch_filepath(name)
        time.sleep(6.5)
        if im is not None:
            print(f"    ok {name} {im.size}")
            return im
    q = SEARCH.get(key, key)
    print(f"    search: {q}")
    time.sleep(4)
    for name in search_commons(q):
        print(f"    try hit: {name}")
        im = fetch_filepath(name)
        time.sleep(6.5)
        if im is not None:
            print(f"    ok {name} {im.size}")
            return im
    return None


def main() -> None:
    keys = list(FIX.keys())
    print(f"Fixing {len(keys)} animals")
    fails = []
    for i, key in enumerate(keys):
        print(f"[{i+1}/{len(keys)}] {key}")
        im = load(key)
        if im is None:
            print("    STILL MISSING")
            fails.append(key)
            continue
        out = fit_full(im)
        path = OUT / f"{key}.png"
        out.save(path, format="PNG", optimize=True)
        print(f"    saved {path.stat().st_size // 1024} KB")
        time.sleep(1.5)
    print("Failed:", fails)
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
