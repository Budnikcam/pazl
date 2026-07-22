"""Download real animal photos (Wikimedia Commons) and save as 1024x1024 puzzle assets."""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets" / "images" / "animals"
USER_ZEBRA = Path(
    r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets"
    r"\c__Users______AppData_Roaming_Cursor_User_workspaceStorage_empty-window_"
    r"images_1f3f7a4c462e43daafe304cebc0c1ec2-b46a096f-e0fa-47d0-924c-967590ff3d8c.png"
)

# filename -> Commons search queries (first successful wins)
ANIMALS: list[tuple[str, list[str]]] = [
    ("europe_fox", ["Vulpes vulpes red fox standing", "Red fox"]),
    ("europe_rabbit", ["European rabbit Oryctolagus", "Wild rabbit"]),
    ("europe_squirrel", ["Red squirrel Sciurus vulgaris", "Eurasian red squirrel"]),
    ("europe_bison", ["European bison Bison bonasus", "Wisent"]),
    ("europe_wolf", ["Gray wolf Canis lupus", "Grey wolf"]),
    ("europe_mink", ["American mink Neovison", "European mink"]),
    ("asia_tiger", ["Bengal tiger Panthera tigris", "Siberian tiger"]),
    ("asia_moose", ["Moose Alces alces", "Eurasian elk"]),
    ("asia_brown_bear", ["Brown bear Ursus arctos", "Kamchatka brown bear"]),
    ("asia_panda", ["Giant panda Ailuropoda", "Giant panda bamboo"]),
    ("asia_snow_leopard", ["Snow leopard Panthera uncia", "Snow leopard"]),
    ("asia_antelope", ["Saiga antelope", "Tibetan antelope chiru", "Blackbuck antelope"]),
    ("africa_lion", ["Lion Panthera leo male", "African lion"]),
    ("africa_elephant", ["African elephant Loxodonta", "African bush elephant"]),
    ("africa_giraffe", ["Giraffe Giraffa", "Masai giraffe"]),
    ("africa_zebra", []),  # from user photo
    ("africa_hippopotamus", ["Hippopotamus amphibius", "Hippopotamus"]),
    ("africa_gorilla", ["Western gorilla Gorilla", "Mountain gorilla"]),
    ("australia_kangaroo", ["Red kangaroo Macropus", "Eastern grey kangaroo"]),
    ("australia_koala", ["Koala Phascolarctos", "Koala bear eucalyptus"]),
    ("australia_platypus", ["Platypus Ornithorhynchus", "Duck-billed platypus"]),
    ("australia_quokka", ["Quokka Setonix brachyurus", "Quokka"]),
    ("australia_crocodile", ["Saltwater crocodile Crocodylus", "Nile crocodile"]),
    ("australia_dingo", ["Dingo Canis familiaris dingo", "Dingo dog Australia"]),
    ("north_america_raccoon", ["Raccoon Procyon lotor", "Common raccoon"]),
    ("north_america_deer", ["White-tailed deer Odocoileus", "Mule deer"]),
    ("north_america_cougar", ["Cougar Puma concolor", "Mountain lion"]),
    ("north_america_beaver", ["North American beaver Castor", "American beaver"]),
    ("north_america_grizzly", ["Grizzly bear Ursus arctos horribilis", "Grizzly bear"]),
    ("north_america_coyote", ["Coyote Canis latrans", "Coyote"]),
    ("south_america_anteater", ["Giant anteater Myrmecophaga", "Giant anteater"]),
    ("south_america_jaguar", ["Jaguar Panthera onca", "Jaguar"]),
    ("south_america_capybara", ["Capybara Hydrochoerus", "Capybara"]),
    ("south_america_sloth", ["Brown-throated sloth", "Three-toed sloth"]),
    ("south_america_llama", ["Llama Lama glama", "Llama"]),
    ("south_america_armadillo", ["Nine-banded armadillo", "Armadillo"]),
]

UA = "AnimalPuzzleApp/1.0 (educational kids puzzle; local asset fetch)"


def http_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def commons_image_url(query: str) -> str | None:
    """Find a usable photo URL via Commons media search."""
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {query}",
            "gsrnamespace": "6",
            "gsrlimit": "8",
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "iiurlwidth": "1280",
        }
    )
    data = http_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = data.get("query", {}).get("pages", {})
    candidates: list[tuple[int, str]] = []
    for page in pages.values():
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = (info.get("mime") or "").lower()
        if mime not in {"image/jpeg", "image/png", "image/webp"}:
            continue
        # Prefer thumburl if present (scaled), else original.
        url = info.get("thumburl") or info.get("url")
        if not url:
            continue
        size = int(info.get("size") or 0)
        candidates.append((size, url))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def to_square_1024(img: Image.Image, *, zoom: float = 1.0) -> Image.Image:
    """Center-crop to square (optional zoom-in) and resize to 1024x1024."""
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h) / max(zoom, 1.0)
    left = (w - side) / 2
    top = (h - side) / 2
    # Bias crop slightly upward so animal heads stay in frame more often.
    top = max(0, top - side * 0.04)
    if top + side > h:
        top = h - side
    cropped = img.crop((int(left), int(top), int(left + side), int(top + side)))
    return cropped.resize((1024, 1024), Image.Resampling.LANCZOS)


def process_zebra() -> None:
    src = USER_ZEBRA if USER_ZEBRA.exists() else OUT_DIR / "africa_zebra.png"
    img = Image.open(src)
    w, h = img.size
    # Tight crop: cut sky (~18%) and extra ground (~12%), keep legs.
    top = int(h * 0.16)
    bottom = int(h * 0.92)
    left = int(w * 0.08)
    right = int(w * 0.92)
    cropped = img.crop((left, top, right, bottom)).convert("RGB")
    # Make square around the zebra body.
    cw, ch = cropped.size
    side = min(cw, ch)
    x0 = (cw - side) // 2
    y0 = max(0, (ch - side) // 2 - int(side * 0.02))
    square = cropped.crop((x0, y0, x0 + side, y0 + side))
    out = square.resize((1024, 1024), Image.Resampling.LANCZOS)
    out_path = OUT_DIR / "africa_zebra.png"
    out.save(out_path, format="PNG", optimize=True)
    print(f"OK zebra <- {src.name} -> {out_path.name}")


def download_one(filename: str, queries: list[str]) -> bool:
    out_path = OUT_DIR / f"{filename}.png"
    last_err: Exception | None = None
    for q in queries:
        try:
            url = commons_image_url(q)
            if not url:
                print(f"  no hit: {filename} / {q}")
                continue
            print(f"  fetch {filename}: {q} -> {url[:80]}...")
            raw = http_bytes(url)
            tmp = OUT_DIR / f"_{filename}_tmp"
            tmp.write_bytes(raw)
            with Image.open(tmp) as im:
                # Reject tiny / weird images
                if min(im.size) < 400:
                    print(f"  skip small {im.size}")
                    tmp.unlink(missing_ok=True)
                    continue
                processed = to_square_1024(im, zoom=1.15)
                processed.save(out_path, format="PNG", optimize=True)
            tmp.unlink(missing_ok=True)
            print(f"OK {out_path.name} ({out_path.stat().st_size} bytes)")
            return True
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"  err {filename}/{q}: {e}")
            time.sleep(0.5)
    if last_err:
        print(f"FAIL {filename}: {last_err}")
    return False


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ok = 0
    fail: list[str] = []

    process_zebra()
    ok += 1

    for filename, queries in ANIMALS:
        if filename == "africa_zebra":
            continue
        if download_one(filename, queries):
            ok += 1
        else:
            fail.append(filename)
        time.sleep(0.35)

    print(f"\nDone: {ok}/36 ok, failed={fail}")
    if fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
