"""Refresh ALL animal assets: real full-body photos, fully inside 1024×1024.

Strategy:
1) Try curated Wikimedia Commons filenames (full-body standing/profile).
2) Fallback: Commons search API (bitmap only).
3) Fit with contain + blurred pad + margin so nothing is cropped.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "animals"
USER_ZEBRA = Path(
    r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets"
    r"\c__Users______AppData_Roaming_Cursor_User_workspaceStorage_empty-window_"
    r"images_1f3f7a4c462e43daafe304cebc0c1ec2-b46a096f-e0fa-47d0-924c-967590ff3d8c.png"
)
UA = "GEOPazl/2.0 (kids educational; full-body animal photos)"
SIZE = 1024
MARGIN = 0.08

# Curated full-body photo candidates (Commons File: titles without File: prefix).
SOURCES: dict[str, list[str]] = {
    "europe_fox": [
        "Red fox Vulpes vulpes.jpg",
        "Vulpes vulpes sitting.jpg",
        "Rotfuchs.jpg",
        "Vulpes vulpes - Red Fox standing.jpg",
    ],
    "europe_rabbit": [
        "Oryctolagus cuniculus Tasikoki.jpg",
        "European rabbit Oryctolagus cuniculus.jpg",
        "Oryctolagus cuniculus.jpg",
    ],
    "europe_squirrel": [
        "Sciurus vulgaris -British Wildlife Centre-8.jpg",
        "Red squirrel Sciurus vulgaris.jpg",
        "Sciurus vulgaris.jpg",
    ],
    "europe_bison": [
        "European bison (Bison bonasus) - standing.jpg",
        "Bison bonasus (Linnaeus 1758).jpg",
        "European bison.jpg",
        "Wisent.jpg",
    ],
    "europe_wolf": [
        "Canis lupus laying in grass.jpg",
        "Gray Wolf Canis lupus.jpg",
        "Canis lupus lupus.jpg",
        "Canis lupus.jpg",
    ],
    "europe_mink": [
        "American mink (Neovison vison).jpg",
        "Neovison vison standing.jpg",
        "American mink.jpg",
        "Neovison vison.jpg",
    ],
    "asia_tiger": [
        "Bengal tiger (Panthera tigris tigris) female 3.jpg",
        "Panthera tigris tigris.jpg",
        "Tiger in the water.jpg",
        "Bengal tiger Panthera.jpg",
    ],
    "asia_moose": [
        "Moose-0.jpg",
        "Alces alces moose standing.jpg",
        "Moose in Alaska.jpg",
        "Alces alces.jpg",
    ],
    "asia_brown_bear": [
        "Ursus arctos - Norway.jpg",
        "Brown bear (Ursus arctos) standing.jpg",
        "Ursus arctos.jpg",
        "Brown bear Ursus.jpg",
    ],
    "asia_panda": [
        "Giant Panda 2004-03-2.jpg",
        "Ailuropoda melanoleuca.jpg",
        "Panda Cub eats bamboo.jpg",
    ],
    "asia_snow_leopard": [
        "Snow leopard (Uncia uncia)2.jpg",
        "Uncia uncia.jpg",
        "Snow leopard Panthera uncia.jpg",
        "Panthera uncia.jpg",
    ],
    "asia_antelope": [
        "Blackbuck antelope.jpg",
        "Antilope cervicapra male.jpg",
        "Antilope cervicapra.jpg",
    ],
    "africa_lion": [
        "Lion waiting in Namibia.jpg",
        "Panthera leo male standing.jpg",
        "African lion.jpg",
        "Panthera leo male.jpg",
    ],
    "africa_elephant": [
        "African Bush Elephant.jpg",
        "Loxodonta africana - standing side.jpg",
        "African elephant.jpg",
        "Loxodonta africana.jpg",
    ],
    "africa_giraffe": [
        "Giraffe (Giraffa camelopardalis) male.jpg",
        "Giraffe in Mikumi National Park.jpg",
        "Masai giraffe.jpg",
        "Giraffa camelopardalis.jpg",
    ],
    "africa_zebra": [],  # user photo preferred
    "africa_hippopotamus": [
        "Hippopotamus amphibius.jpg",
        "Hippo (Hippopotamus amphibius).jpg",
        "Hippopotamus in the wild.jpg",
    ],
    "africa_gorilla": [
        "Western Lowland Gorilla.jpg",
        "Gorilla gorilla gorilla.jpg",
        "Gorilla beringei.jpg",
    ],
    "australia_kangaroo": [
        "Macropus rufus - Red kangaroo male.jpg",
        "Red kangaroo.jpg",
        "Eastern Grey Kangaroo.jpg",
        "Macropus rufus.jpg",
    ],
    "australia_koala": [
        "Koala climbing tree.jpg",
        "Koala Phascolarctos cinereus.jpg",
        "Phascolarctos cinereus.jpg",
    ],
    "australia_platypus": [
        "Platypus.jpg",
        "Ornithorhynchus anatinus.jpg",
    ],
    "australia_quokka": [
        "Quokka Setonix brachyurus.jpg",
        "Quokka.jpg",
        "Setonix brachyurus.jpg",
    ],
    "australia_crocodile": [
        "Crocodylus porosus Australia.jpg",
        "Saltwater crocodile.jpg",
        "Crocodylus porosus.jpg",
    ],
    "australia_dingo": [
        "Dingo (Canis lupus dingo).jpg",
        "Canis lupus dingo.jpg",
        "Dingo.jpg",
        "Australian dingo.jpg",
    ],
    "north_america_raccoon": [
        "Procyon lotor (Common raccoon).jpg",
        "Raccoon in Central Park.jpg",
        "Raccoon.jpg",
        "Procyon lotor.jpg",
    ],
    "north_america_deer": [
        "White-tailed deer.jpg",
        "Odocoileus virginianus.jpg",
        "Whitetail Deer.jpg",
    ],
    "north_america_cougar": [
        "Mountain lion puma.jpg",
        "Puma concolor.jpg",
        "Cougar.jpg",
    ],
    "north_america_beaver": [
        "American Beaver.jpg",
        "Castor canadensis.jpg",
        "North American beaver.jpg",
    ],
    "north_america_grizzly": [
        "Grizzly Bear Yellowstone.jpg",
        "Ursus arctos horribilis.jpg",
        "Grizzly bear.jpg",
    ],
    "north_america_coyote": [
        "Canis latrans.jpg",
        "Coyote portrait.jpg",
        "Coyote Canis latrans.jpg",
    ],
    "south_america_anteater": [
        "Giant anteater.jpg",
        "Myrmecophaga tridactyla.jpg",
        "Giant Anteater (Myrmecophaga tridactyla).jpg",
    ],
    "south_america_jaguar": [
        "Panthera onca at the Toronto Zoo.jpg",
        "Jaguar (Panthera onca).jpg",
        "Panthera onca.jpg",
    ],
    "south_america_capybara": [
        "Capybara (Hydrochoerus hydrochaeris).JPG",
        "Hydrochoerus hydrochaeris.jpg",
        "Capybara.jpg",
    ],
    "south_america_sloth": [
        "Bradypus variegatus.jpg",
        "Three-toed sloth.jpg",
        "Brown-throated sloth.jpg",
    ],
    "south_america_llama": [
        "Llama (Lama glama).jpg",
        "Lama glama.jpg",
        "Llama.jpg",
    ],
    "south_america_armadillo": [
        "Nine-banded armadillo.jpg",
        "Dasypus novemcinctus.jpg",
        "Armadillo.jpg",
    ],
}

# Search queries when curated files miss (full animal wording helps).
SEARCH: dict[str, str] = {
    "europe_fox": "red fox standing full body",
    "europe_rabbit": "european rabbit full body",
    "europe_squirrel": "red squirrel sciurus vulgaris full",
    "europe_bison": "european bison standing wisent",
    "europe_wolf": "gray wolf standing full body",
    "europe_mink": "american mink full body standing",
    "asia_tiger": "bengal tiger standing full body",
    "asia_moose": "moose alces alces standing full body",
    "asia_brown_bear": "brown bear ursus arctos standing full",
    "asia_panda": "giant panda full body",
    "asia_snow_leopard": "snow leopard full body standing",
    "asia_antelope": "blackbuck antelope standing",
    "africa_lion": "african lion male standing full body",
    "africa_elephant": "african elephant side view full body",
    "africa_giraffe": "giraffe standing full body",
    "africa_zebra": "plains zebra standing full body",
    "africa_hippopotamus": "hippopotamus amphibius photo full body",
    "africa_gorilla": "gorilla walking full body",
    "australia_kangaroo": "red kangaroo standing full body",
    "australia_koala": "koala full body tree",
    "australia_platypus": "platypus swimming photo",
    "australia_quokka": "quokka full body standing",
    "australia_crocodile": "saltwater crocodile photo full body",
    "australia_dingo": "dingo canis lupus dingo full body",
    "north_america_raccoon": "raccoon procyon lotor full body",
    "north_america_deer": "white-tailed deer standing full body",
    "north_america_cougar": "cougar puma concolor full body",
    "north_america_beaver": "american beaver full body",
    "north_america_grizzly": "grizzly bear standing full body",
    "north_america_coyote": "coyote canis latrans full body standing",
    "south_america_anteater": "giant anteater full body walking",
    "south_america_jaguar": "jaguar panthera onca full body",
    "south_america_capybara": "capybara full body",
    "south_america_sloth": "three-toed sloth full body hanging",
    "south_america_llama": "llama lama glama standing full body",
    "south_america_armadillo": "nine-banded armadillo full body walking",
}

BAD_TITLE_BITS = (
    "map",
    "range",
    "distribution",
    "skeleton",
    "skull",
    "fossil",
    "logo",
    "icon",
    "diagram",
    "drawing",
    "engraving",
    "illustration",
    "painting",
    "stamp",
    "coin",
    "flag",
    "location",
    "sign",
    "truck",
    "vehicle",
    "car ",
    "svg",
)


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def fetch_filepath(name: str) -> Image.Image | None:
    url = (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        + urllib.parse.quote(name.replace(" ", "_"))
        + f"?width={SIZE * 2}"
    )
    try:
        raw = http_bytes(url)
        if len(raw) < 40000:
            return None
        tmp = OUT / "_tmp.bin"
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        tmp.unlink(missing_ok=True)
        if min(im.size) < 400:
            return None
        # Reject tiny / weird aspect (maps sometimes huge but ok)
        return im
    except Exception as e:  # noqa: BLE001
        print(f"    filepath fail {name}: {e}")
        return None


def search_commons(query: str, limit: int = 8) -> list[str]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": str(SIZE * 2),
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        data = json.loads(http_bytes(url).decode("utf-8", errors="ignore"))
    except Exception as e:  # noqa: BLE001
        print(f"    search fail: {e}")
        return []
    pages = data.get("query", {}).get("pages", {})
    titles: list[str] = []
    for page in pages.values():
        title = page.get("title", "")
        if not title.startswith("File:"):
            continue
        name = title[5:]
        low = name.lower()
        if any(b in low for b in BAD_TITLE_BITS):
            continue
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        mime = (infos[0].get("mime") or "").lower()
        if not mime.startswith("image/"):
            continue
        if mime.endswith("svg+xml"):
            continue
        size = infos[0].get("size") or 0
        if size < 80000:
            continue
        titles.append(name)
    return titles


def fit_full_animal(img: Image.Image, margin: float = MARGIN) -> Image.Image:
    """Entire source image fits inside square; pad with blurred photo."""
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(1.06)
    img = ImageEnhance.Contrast(img).enhance(1.04)

    bg = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(32))
    bg = ImageEnhance.Brightness(bg).enhance(0.9)

    avail = int(SIZE * (1.0 - 2 * margin))
    w, h = img.size
    scale = min(avail / w, avail / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = bg.copy()
    canvas.paste(resized, ((SIZE - nw) // 2, (SIZE - nh) // 2))
    return canvas


def load_image(key: str) -> Image.Image:
    if key == "africa_zebra" and USER_ZEBRA.exists():
        print("    source: user zebra photo")
        return Image.open(USER_ZEBRA).convert("RGB")

    for name in SOURCES.get(key, []):
        print(f"    try file: {name}")
        im = fetch_filepath(name)
        if im is not None:
            print(f"    ok file {name} {im.size}")
            time.sleep(2.5)
            return im
        time.sleep(1.0)

    q = SEARCH.get(key, key.replace("_", " "))
    print(f"    search: {q}")
    for name in search_commons(q):
        print(f"    try search hit: {name}")
        im = fetch_filepath(name)
        if im is not None:
            print(f"    ok search {name} {im.size}")
            time.sleep(2.5)
            return im
        time.sleep(1.0)

    path = OUT / f"{key}.png"
    print(f"    FALLBACK existing {path.name}")
    return Image.open(path).convert("RGB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    keys = sorted(SOURCES.keys())
    print(f"Refreshing {len(keys)} full-body animals -> {OUT}")
    fails: list[str] = []
    for i, key in enumerate(keys):
        print(f"[{i + 1}/{len(keys)}] {key}")
        try:
            src = load_image(key)
            # Mild trim of pure white edges sometimes left by studio shots
            out = fit_full_animal(src, margin=MARGIN)
            path = OUT / f"{key}.png"
            out.save(path, format="PNG", optimize=True)
            print(f"    saved {path.stat().st_size // 1024} KB")
        except Exception as e:  # noqa: BLE001
            print(f"    ERROR {e}")
            fails.append(key)
        time.sleep(0.4)
    print("Done. Failed:", fails)
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
