"""Dense full-body crops for all animals.

Rule: entire animal (head + legs) must be inside the frame.
Square is made with side = max(w, h) so nothing is cut; then resize to 1024.
Optional soft edge fill only when the source is not already square.
"""

from __future__ import annotations

import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "animals"
USER_ZEBRA = Path(
    r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets"
    r"\c__Users______AppData_Roaming_Cursor_User_workspaceStorage_empty-window_"
    r"images_1f3f7a4c462e43daafe304cebc0c1ec2-b46a096f-e0fa-47d0-924c-967590ff3d8c.png"
)
UA = "AnimalPuzzleKids/1.3 (full-body dense crops)"

SOURCES: dict[str, list[str]] = {
    "europe_fox": [
        "Vulpes vulpes - Red Fox standing.jpg",
        "Red fox Vulpes vulpes.jpg",
        "Fox - Vulpes vulpes.jpg",
        "Rotfuchs.jpg",
    ],
    "europe_rabbit": ["Oryctolagus cuniculus.jpg", "European rabbit Oryctolagus.jpg"],
    "europe_squirrel": ["Sciurus vulgaris.jpg", "Red squirrel Sciurus.jpg"],
    "europe_bison": ["Bison bonasus.jpg", "European bison.jpg", "Wisent.jpg"],
    "europe_wolf": ["Canis lupus.jpg", "Gray wolf Canis lupus.jpg"],
    "europe_mink": ["Neovison vison.jpg", "American mink.jpg"],
    "asia_tiger": ["Panthera tigris tigris.jpg", "Bengal tiger Panthera.jpg"],
    "asia_moose": ["Alces alces.jpg", "Moose in Alaska.jpg"],
    "asia_brown_bear": ["Ursus arctos.jpg", "Brown bear Ursus.jpg"],
    "asia_panda": ["Ailuropoda melanoleuca.jpg", "Giant Panda 2004-03-2.jpg"],
    "asia_snow_leopard": ["Uncia uncia.jpg", "Snow leopard Panthera uncia.jpg"],
    "asia_antelope": ["Blackbuck antelope.jpg", "Antilope cervicapra.jpg"],
    "africa_lion": ["Lion waiting in Namibia.jpg", "Panthera leo male.jpg"],
    "africa_elephant": ["African Bush Elephant.jpg", "Loxodonta africana.jpg"],
    "africa_giraffe": [
        "Giraffe (Giraffa camelopardalis) male.jpg",
        "Masai giraffe.jpg",
        "Giraffa tippelskirchi.jpg",
        "Giraffe in Mikumi National Park.jpg",
    ],
    "africa_zebra": [],
    "africa_hippopotamus": ["Hippopotamus amphibius.jpg"],
    "africa_gorilla": ["Western Lowland Gorilla.jpg", "Gorilla beringei.jpg"],
    "australia_kangaroo": ["Red kangaroo.jpg", "Macropus rufus.jpg"],
    "australia_koala": ["Koala Phascolarctos cinereus.jpg", "Koala climbing tree.jpg"],
    "australia_platypus": ["Platypus.jpg", "Ornithorhynchus anatinus.jpg"],
    "australia_quokka": ["Quokka.jpg", "Setonix brachyurus.jpg"],
    "australia_crocodile": ["Crocodylus porosus.jpg"],
    "australia_dingo": ["Dingo.jpg"],
    "north_america_raccoon": ["Procyon lotor (Common raccoon).jpg", "Raccoon.jpg"],
    "north_america_deer": ["Odocoileus virginianus.jpg"],
    "north_america_cougar": ["Cougar.jpg", "Puma concolor.jpg"],
    "north_america_beaver": ["American Beaver.jpg", "Castor canadensis.jpg"],
    "north_america_grizzly": ["Grizzly Bear Yellowstone.jpg"],
    "north_america_coyote": ["Canis latrans.jpg"],
    "south_america_anteater": ["Myrmecophaga tridactyla.jpg"],
    "south_america_jaguar": ["Panthera onca at the Toronto Zoo.jpg"],
    "south_america_capybara": ["Capybara (Hydrochoerus hydrochaeris).JPG"],
    "south_america_sloth": ["Bradypus variegatus.jpg"],
    "south_america_llama": ["Llama.jpg", "Lama glama.jpg"],
    "south_america_armadillo": ["Armadillo.jpg", "Dasypus novemcinctus.jpg"],
}

# Loose enough to keep head+legs; only trim obvious empty sky/ground.
HINTS: dict[str, tuple[float, float, float, float]] = {
    "africa_zebra": (0.12, 0.22, 0.88, 0.88),
    "africa_giraffe": (0.20, 0.02, 0.80, 0.99),
    "africa_elephant": (0.02, 0.05, 0.98, 0.98),
    "africa_lion": (0.08, 0.08, 0.92, 0.98),
    "africa_hippopotamus": (0.02, 0.10, 0.98, 0.98),
    "africa_gorilla": (0.10, 0.05, 0.90, 0.98),
    "asia_moose": (0.05, 0.02, 0.95, 0.98),
    "asia_tiger": (0.05, 0.05, 0.95, 0.98),
    "asia_panda": (0.10, 0.05, 0.90, 0.98),
    "asia_snow_leopard": (0.08, 0.05, 0.92, 0.98),
    "asia_brown_bear": (0.08, 0.05, 0.92, 0.98),
    "asia_antelope": (0.08, 0.05, 0.92, 0.98),
    "europe_fox": (0.10, 0.05, 0.90, 0.98),
    "europe_rabbit": (0.10, 0.08, 0.90, 0.98),
    "europe_squirrel": (0.12, 0.05, 0.88, 0.98),
    "europe_bison": (0.05, 0.08, 0.95, 0.98),
    "europe_wolf": (0.08, 0.05, 0.92, 0.98),
    "europe_mink": (0.10, 0.08, 0.90, 0.98),
    "australia_kangaroo": (0.15, 0.02, 0.85, 0.99),
    "australia_koala": (0.12, 0.02, 0.88, 0.98),
    "australia_platypus": (0.05, 0.12, 0.95, 0.95),
    "australia_quokka": (0.12, 0.08, 0.88, 0.98),
    "australia_crocodile": (0.02, 0.15, 0.98, 0.95),
    "australia_dingo": (0.10, 0.05, 0.90, 0.98),
    "north_america_raccoon": (0.10, 0.05, 0.90, 0.98),
    "north_america_deer": (0.10, 0.02, 0.90, 0.99),
    "north_america_cougar": (0.08, 0.05, 0.92, 0.98),
    "north_america_beaver": (0.08, 0.08, 0.92, 0.98),
    "north_america_grizzly": (0.08, 0.05, 0.92, 0.98),
    "north_america_coyote": (0.10, 0.05, 0.90, 0.98),
    "south_america_anteater": (0.05, 0.08, 0.95, 0.98),
    "south_america_jaguar": (0.08, 0.05, 0.92, 0.98),
    "south_america_capybara": (0.05, 0.10, 0.95, 0.98),
    "south_america_sloth": (0.10, 0.02, 0.90, 0.98),
    "south_america_llama": (0.15, 0.02, 0.85, 0.99),
    "south_america_armadillo": (0.08, 0.12, 0.92, 0.95),
}


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def fetch(name: str) -> Image.Image | None:
    url = (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        + quote(name.replace(" ", "_"))
        + "?width=1600"
    )
    try:
        raw = http_bytes(url)
        if len(raw) < 25000:
            return None
        tmp = OUT / "_tmp_fetch.bin"
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        tmp.unlink(missing_ok=True)
        if min(im.size) < 350:
            return None
        return im
    except Exception as e:  # noqa: BLE001
        print(f"    fail {name}: {e}")
        return None


def dense_full_body(
    img: Image.Image,
    hint: tuple[float, float, float, float] | None,
) -> Image.Image:
    """Keep full animal; square via MAX side (pad shorter axis), then 1024."""
    img = img.convert("RGB")
    w, h = img.size
    if hint:
        l, t, r, b = hint
        img = img.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
        w, h = img.size

    side = max(w, h)
    # Soft fill from the photo itself (not empty bars).
    bg = img.resize((side, side), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(18))
    bg = ImageEnhance.Brightness(bg).enhance(0.88)

    canvas = bg.copy()
    x = (side - w) // 2
    y = (side - h) // 2
    canvas.paste(img, (x, y))

    out = canvas.resize((1024, 1024), Image.Resampling.LANCZOS)
    out = ImageEnhance.Color(out).enhance(1.05)
    out = ImageEnhance.Contrast(out).enhance(1.04)
    return out


def load_source(key: str) -> Image.Image:
    if key == "africa_zebra" and USER_ZEBRA.exists():
        print("    source: user zebra")
        return Image.open(USER_ZEBRA).convert("RGB")

    for name in SOURCES.get(key, []):
        print(f"    try: {name}")
        im = fetch(name)
        if im is not None:
            print(f"    got: {name} {im.size}")
            time.sleep(3.2)
            return im
        time.sleep(1.2)

    path = OUT / f"{key}.png"
    print(f"    fallback {path.name}")
    return Image.open(path).convert("RGB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    keys = sorted(SOURCES.keys())
    print(f"Full-body dense crop: {len(keys)}")
    fail = []
    for i, key in enumerate(keys):
        print(f"[{i+1}/{len(keys)}] {key}")
        try:
            src = load_source(key)
            out = dense_full_body(src, HINTS.get(key))
            path = OUT / f"{key}.png"
            out.save(path, format="PNG", optimize=True)
            print(f"    saved {path.stat().st_size}")
        except Exception as e:  # noqa: BLE001
            print(f"    ERROR {e}")
            fail.append(key)
        time.sleep(0.3)
    print("Failed:", fail)
    if fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
