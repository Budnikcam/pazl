"""Reprocess animal photos so the FULL animal fits in a 1024×1024 frame.

Uses contain + blurred background (no aggressive crop that cuts limbs).
Optionally refreshes a few weak shots from Wikimedia FilePath.
"""

from __future__ import annotations

import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "animals"
USER_ZEBRA = Path(
    r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets"
    r"\c__Users______AppData_Roaming_Cursor_User_workspaceStorage_empty-window_"
    r"images_1f3f7a4c462e43daafe304cebc0c1ec2-b46a096f-e0fa-47d0-924c-967590ff3d8c.png"
)
UA = "AnimalPuzzleKids/1.1 (educational full-body assets)"

# Prefer alternate full-body photos for animals that were cropped awkwardly.
REFRESH: dict[str, list[str]] = {
    "africa_zebra": [],  # user photo
    "africa_giraffe": ["Giraffe standing.jpg", "Giraffa camelopardalis.jpg"],
    "asia_moose": ["Moose in Alaska.jpg", "Alces alces.jpg"],
    "australia_kangaroo": ["Red kangaroo.jpg", "Eastern Grey Kangaroo.jpg"],
    "europe_bison": ["European bison.jpg", "Wisent.jpg"],
    "africa_elephant": ["African elephant.jpg", "Loxodonta africana.jpg"],
    "south_america_llama": ["Llama.jpg", "Lama glama.jpg"],
    "australia_platypus": ["Platypus.jpg"],
    "europe_mink": ["American mink.jpg", "Neovison vison.jpg"],
}


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def fetch_commons(name: str) -> Image.Image | None:
    url = (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        + quote(name.replace(" ", "_"))
        + "?width=1600"
    )
    try:
        raw = http_bytes(url)
        if len(raw) < 30000:
            return None
        tmp = OUT / "_fetch.bin"
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        tmp.unlink(missing_ok=True)
        if min(im.size) < 400:
            return None
        return im
    except Exception as e:  # noqa: BLE001
        print(f"  fetch fail {name}: {e}")
        return None


def fit_full_animal(img: Image.Image, size: int = 1024, margin: float = 0.06) -> Image.Image:
    """Scale entire image into square with margin; fill empty area with blurred photo."""
    img = img.convert("RGB")
    # Soften slightly for kids UI
    img = ImageEnhance.Color(img).enhance(1.08)
    img = ImageEnhance.Contrast(img).enhance(1.05)

    bg = img.resize((size, size), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.92)

    avail = int(size * (1.0 - 2 * margin))
    w, h = img.size
    scale = min(avail / w, avail / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = bg.copy()
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas


def process_zebra() -> Image.Image:
    src = USER_ZEBRA if USER_ZEBRA.exists() else OUT / "africa_zebra.png"
    img = Image.open(src).convert("RGB")
    w, h = img.size
    # Mild crop of excess sky/ground but KEEP full zebra (contain-friendly).
    left, right = int(w * 0.10), int(w * 0.90)
    top, bottom = int(h * 0.18), int(h * 0.90)
    return fit_full_animal(img.crop((left, top, right, bottom)), margin=0.04)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(OUT.glob("*.png"))
    print(f"Processing {len(files)} images...")

    for path in files:
        key = path.stem
        print(f"-> {key}")
        img: Image.Image | None = None

        if key == "africa_zebra":
            img = process_zebra()
        else:
            for name in REFRESH.get(key, []):
                img = fetch_commons(name)
                if img is not None:
                    print(f"   refreshed from {name}")
                    time.sleep(4)
                    break
            if img is None:
                img = Image.open(path).convert("RGB")
            img = fit_full_animal(img, margin=0.055)

        img.save(path, format="PNG", optimize=True)
        print(f"   saved {path.stat().st_size}")

    print("Done.")


if __name__ == "__main__":
    main()
