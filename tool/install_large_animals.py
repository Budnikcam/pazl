"""Install generated full-body animals with LARGE framing (animal fills ~90%)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

GEN = Path(r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets")
OUT = Path(r"C:\Users\Иван\Projects\animal_puzzle\assets\images\animals")
SIZE = 1024
# Small margin = larger animal (Valeria: need to see animals bigger).
MARGIN = 0.035

KEYS = [
    "europe_fox", "europe_rabbit", "europe_squirrel", "europe_bison", "europe_wolf", "europe_mink",
    "asia_tiger", "asia_moose", "asia_brown_bear", "asia_panda", "asia_snow_leopard", "asia_antelope",
    "africa_lion", "africa_elephant", "africa_giraffe", "africa_zebra", "africa_hippopotamus", "africa_gorilla",
    "australia_kangaroo", "australia_koala", "australia_platypus", "australia_quokka", "australia_crocodile", "australia_dingo",
    "north_america_raccoon", "north_america_deer", "north_america_cougar", "north_america_beaver", "north_america_grizzly", "north_america_coyote",
    "south_america_anteater", "south_america_jaguar", "south_america_capybara", "south_america_sloth", "south_america_llama", "south_america_armadillo",
]


def trim_white(img: Image.Image) -> Image.Image:
    """Trim near-white / near-uniform borders so subject gets larger."""
    rgb = img.convert("RGB")
    # Build mask of non-background (not very light)
    gray = ImageOps.grayscale(rgb)
    # Invert so subject is white-ish for getbbox on dark animals too — use color variance
    w, h = rgb.size
    px = rgb.load()
    # Find bounding box of pixels that differ from corner color
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    br = sum(c[0] for c in corners) // 4
    bg = sum(c[1] for c in corners) // 4
    bb = sum(c[2] for c in corners) // 4
    thresh = 28
    minx, miny, maxx, maxy = w, h, 0, 0
    step = max(1, min(w, h) // 256)
    found = False
    for y in range(0, h, step):
        for x in range(0, w, step):
            r, g, b = px[x, y]
            if abs(r - br) + abs(g - bg) + abs(b - bb) > thresh:
                found = True
                if x < minx:
                    minx = x
                if y < miny:
                    miny = y
                if x > maxx:
                    maxx = x
                if y > maxy:
                    maxy = y
    if not found:
        return rgb
    # Expand a bit so we don't cut ears/tails
    pad = int(min(w, h) * 0.02)
    minx = max(0, minx - pad)
    miny = max(0, miny - pad)
    maxx = min(w - 1, maxx + pad)
    maxy = min(h - 1, maxy + pad)
    return rgb.crop((minx, miny, maxx + 1, maxy + 1))


def fit_large(img: Image.Image) -> Image.Image:
    img = trim_white(img.convert("RGB"))
    img = ImageEnhance.Color(img).enhance(1.08)
    img = ImageEnhance.Contrast(img).enhance(1.06)

    bg = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(26))
    bg = ImageEnhance.Brightness(bg).enhance(0.88)

    avail = int(SIZE * (1.0 - 2 * MARGIN))
    w, h = img.size
    scale = min(avail / w, avail / h)
    # Extra 8% zoom toward filling the frame while still keeping full subject
    scale *= 1.08
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    # If slightly larger than avail, clamp to avail (still full animal from trimmed source)
    if nw > avail or nh > avail:
        scale = min(avail / w, avail / h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = bg.copy()
    canvas.paste(resized, ((SIZE - nw) // 2, (SIZE - nh) // 2))
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    missing = []
    for key in KEYS:
        src = GEN / f"{key}.png"
        if not src.exists():
            missing.append(key)
            print(f"MISSING {key}")
            continue
        out = fit_large(Image.open(src))
        path = OUT / f"{key}.png"
        out.save(path, format="PNG", optimize=True)
        print(f"OK {key} {path.stat().st_size // 1024}KB")
    print("Missing:", missing)
    if missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
