"""Resume downloading only missing animal photos via direct Commons FilePath URLs."""

from __future__ import annotations

import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets" / "images" / "animals"
UA = "AnimalPuzzleKids/1.0 (offline educational assets; contact: local)"

# Direct Wikimedia filenames (stable FilePath redirects).
FILES: dict[str, list[str]] = {
    "europe_bison": ["European bison (Bison bonasus) male - Poznań Old Zoo 02.jpg", "Wisent.jpg"],
    "europe_mink": ["American Mink (Neovison vison).jpg", "European Mink.jpg"],
    "asia_moose": ["Alces alces 2.jpg", "Moose-Superior.jpg"],
    "asia_brown_bear": ["Brown bear (Ursus arctos arctos) running.jpg", "Ursus arctos - Norway.jpg"],
    "asia_panda": ["Giant Panda 2004-03-2.jpg", "Ailuropoda melanoleuca - Chengdu.jpg"],
    "asia_snow_leopard": ["Uncia uncia.jpg", "Snow leopard portrait.jpg"],
    "asia_antelope": ["Blackbuck antelope.jpg", "Saiga tatarica.jpg"],
    "africa_lion": ["Lion waiting in Namibia.jpg", "Panthera leo.jpg"],
    "africa_elephant": ["African Bush Elephant.jpg", "Loxodonta africana.jpg"],
    "africa_giraffe": ["Giraffa camelopardalis tippelskirchi.jpg", "Giraffe standing.jpg"],
    "africa_hippopotamus": ["Hippopotamus amphibius.jpg", "Hippo pod.jpg"],
    "africa_gorilla": ["Mountain gorilla (Gorilla beringei beringei).jpg", "Gorilla gorilla gorilla.jpg"],
    "australia_kangaroo": ["Red kangaroo.jpg", "Macropus rufus1.jpg"],
    "australia_koala": ["Koala climbing tree.jpg", "Phascolarctos cinereus.jpg"],
    "australia_platypus": ["Platypus.jpg", "Ornithorhynchus anatinus.jpg"],
    "australia_quokka": ["Quokka Steavie.jpg", "Setonix brachyurus Rottnest.jpg"],
    "australia_crocodile": ["Crocodylus porosus.jpg", "Saltwater Crocodile.jpg"],
    "australia_dingo": ["Canis lupus dingo1.jpg", "Dingo walking.jpg"],
    "north_america_raccoon": ["Procyon lotor (Common raccoon).jpg", "Raccoon in Central Park.jpg"],
    "north_america_deer": ["Odocoileus virginianus.jpg", "White-tailed deer.jpg"],
    "north_america_cougar": ["Puma concolor.jpg", "Mountain Lion in Glacier.jpg"],
    "north_america_beaver": ["American Beaver.jpg", "Castor canadensis.jpg"],
    "north_america_grizzly": ["Grizzly Bear Yellowstone.jpg", "Ursus arctos horribilis.jpg"],
    "north_america_coyote": ["Canis latrans.jpg", "Coyote California.jpg"],
    "south_america_anteater": ["Myrmecophaga tridactyla.jpg", "Giant Anteater.jpg"],
    "south_america_jaguar": ["Panthera onca at the Toronto Zoo.jpg", "Jaguar walking.jpg"],
    "south_america_capybara": ["Capybara (Hydrochoerus hydrochaeris).JPG", "Hydrochoerus hydrochaeris.jpg"],
    "south_america_sloth": ["Bradypus variegatus.jpg", "Brown-throated three-toed sloth.jpg"],
    "south_america_llama": ["Llama lying down.jpg", "Lama glama.jpg"],
}


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/*,*/*"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def to_square_1024(img: Image.Image, zoom: float = 1.12) -> Image.Image:
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h) / max(zoom, 1.0)
    left = (w - side) / 2
    top = max(0, (h - side) / 2 - side * 0.05)
    if top + side > h:
        top = h - side
    cropped = img.crop((int(left), int(top), int(left + side), int(top + side)))
    return cropped.resize((1024, 1024), Image.Resampling.LANCZOS)


def is_photo(path: Path) -> bool:
    """Heuristic: generated drawings were small-ish PNGs with flat colors; real photos are larger."""
    if not path.exists():
        return False
    # Re-fetch if still a tiny generated illustration (~usually <400KB for our old assets)
    # Real photos we saved are typically >1MB. Zebra from user may vary.
    size = path.stat().st_size
    if path.name == "africa_zebra.png":
        return size > 100_000
    # Already downloaded photos in previous run
    if size > 900_000:
        return True
    # Check if it looks like our cartoon (has large flat regions) — size fallback
    return size > 900_000


def fetch_one(key: str, names: list[str]) -> bool:
    out = OUT_DIR / f"{key}.png"
    for name in names:
        url = (
            "https://commons.wikimedia.org/wiki/Special:FilePath/"
            + urllib_parse_quote(name)
            + "?width=1280"
        )
        try:
            print(f"GET {key}: {name}")
            raw = http_bytes(url)
            if len(raw) < 20_000:
                print(f"  too small ({len(raw)})")
                continue
            tmp = OUT_DIR / f"_{key}.bin"
            tmp.write_bytes(raw)
            with Image.open(tmp) as im:
                if min(im.size) < 350:
                    print(f"  skip dim {im.size}")
                    tmp.unlink(missing_ok=True)
                    continue
                to_square_1024(im).save(out, format="PNG", optimize=True)
            tmp.unlink(missing_ok=True)
            print(f"OK {out.name} ({out.stat().st_size})")
            return True
        except Exception as e:  # noqa: BLE001
            print(f"  fail: {e}")
            time.sleep(2)
    return False


def urllib_parse_quote(s: str) -> str:
    from urllib.parse import quote

    return quote(s.replace(" ", "_"))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Cooling down 45s after previous 429...")
    time.sleep(45)

    missing = [k for k, _ in FILES.items() if not is_photo(OUT_DIR / f"{k}.png")]
    # Also re-check animals not in FILES that might still be drawings
    all_keys = [
        "europe_fox", "europe_rabbit", "europe_squirrel", "europe_bison", "europe_wolf", "europe_mink",
        "asia_tiger", "asia_moose", "asia_brown_bear", "asia_panda", "asia_snow_leopard", "asia_antelope",
        "africa_lion", "africa_elephant", "africa_giraffe", "africa_zebra", "africa_hippopotamus", "africa_gorilla",
        "australia_kangaroo", "australia_koala", "australia_platypus", "australia_quokka", "australia_crocodile", "australia_dingo",
        "north_america_raccoon", "north_america_deer", "north_america_cougar", "north_america_beaver", "north_america_grizzly", "north_america_coyote",
        "south_america_anteater", "south_america_jaguar", "south_america_capybara", "south_america_sloth", "south_america_llama", "south_america_armadillo",
    ]
    for k in all_keys:
        p = OUT_DIR / f"{k}.png"
        if k == "africa_zebra":
            continue
        if k not in FILES and not is_photo(p):
            print(f"WARNING still drawing-like: {k} size={p.stat().st_size if p.exists() else 0}")

    print(f"Need to fetch: {len(missing)} -> {missing}")
    fail = []
    for i, key in enumerate(missing):
        if not fetch_one(key, FILES[key]):
            fail.append(key)
        if i < len(missing) - 1:
            time.sleep(6)
    print(f"Failed: {fail}")
    # Final report
    drawings = [k for k in all_keys if k != "africa_zebra" and not is_photo(OUT_DIR / f"{k}.png")]
    print(f"Still not photo-sized: {drawings}")
    if fail or drawings:
        raise SystemExit(1)
    print("All 36 look like photos.")


if __name__ == "__main__":
    main()
