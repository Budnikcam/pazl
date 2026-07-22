"""Recompose animal PNGs on contrasting solid backgrounds.

Dark animals → light bg; light animals → dark bg.
Tries rembg for clean cutout; falls back to trimmed full frame on solid pad.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

OUT = Path(r"C:\Users\Иван\Projects\animal_puzzle\assets\images\animals")
SIZE = 1024
MARGIN = 0.04

LIGHT_BG = (245, 250, 252)  # soft cool light
LIGHT_BG2 = (255, 248, 240)  # warm cream
DARK_BG = (28, 48, 52)  # deep teal-ink
DARK_BG2 = (42, 36, 32)  # soft dark brown


def mean_luma(img: Image.Image) -> float:
    g = ImageOps.grayscale(img.resize((64, 64), Image.Resampling.BOX))
    data = list(g.getdata())
    return sum(data) / max(1, len(data))


def center_luma(img: Image.Image) -> float:
    w, h = img.size
    cx0, cy0 = int(w * 0.25), int(h * 0.2)
    cx1, cy1 = int(w * 0.75), int(h * 0.85)
    return mean_luma(img.crop((cx0, cy0, cx1, cy1)))


def pick_bg(luma: float) -> tuple[int, int, int]:
    # Dark subject → light background (and vice versa)
    if luma < 118:
        return LIGHT_BG if luma < 90 else LIGHT_BG2
    if luma > 155:
        return DARK_BG if luma > 180 else DARK_BG2
    # Mid tones: slightly opposite nudge
    return LIGHT_BG2 if luma < 140 else DARK_BG


def try_cutout(rgb: Image.Image) -> Image.Image | None:
    try:
        from rembg import remove  # type: ignore
    except Exception:
        return None
    try:
        rgba = remove(rgb.convert("RGBA"))
        if not isinstance(rgba, Image.Image):
            rgba = Image.open(rgba).convert("RGBA")  # type: ignore[arg-type]
        else:
            rgba = rgba.convert("RGBA")
        # Reject empty / almost empty alpha
        alpha = rgba.getchannel("A")
        if mean_luma(alpha) < 8:
            return None
        return rgba
    except Exception as e:  # noqa: BLE001
        print(f"  rembg fail: {e}")
        return None


def trim_rgba(img: Image.Image) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return img
    # Small pad so ears/tails aren't tight
    w, h = img.size
    l, t, r, b = bbox
    pad = int(min(w, h) * 0.02)
    return img.crop(
        (max(0, l - pad), max(0, t - pad), min(w, r + pad), min(h, b + pad))
    )


def compose_rgba(subject: Image.Image, bg: tuple[int, int, int]) -> Image.Image:
    subject = trim_rgba(subject.convert("RGBA"))
    canvas = Image.new("RGBA", (SIZE, SIZE), bg + (255,))
    avail = int(SIZE * (1.0 - 2 * MARGIN))
    w, h = subject.size
    scale = min(avail / w, avail / h) * 1.05
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    if nw > avail or nh > avail:
        scale = min(avail / w, avail / h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = subject.resize((nw, nh), Image.Resampling.LANCZOS)
    # Soft shadow under subject for "pop"
    shadow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sh = resized.split()[-1].point(lambda a: int(a * 0.35))
    shadow_img = Image.merge(
        "RGBA",
        (
            Image.new("L", resized.size, 0),
            Image.new("L", resized.size, 0),
            Image.new("L", resized.size, 0),
            sh,
        ),
    )
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(10))
    ox, oy = (SIZE - nw) // 2, (SIZE - nh) // 2
    canvas.alpha_composite(shadow_img, (ox + 4, oy + 8))
    canvas.alpha_composite(resized, (ox, oy))
    out = canvas.convert("RGB")
    out = ImageEnhance.Color(out).enhance(1.06)
    out = ImageEnhance.Contrast(out).enhance(1.05)
    return out


def compose_fallback(rgb: Image.Image, bg: tuple[int, int, int]) -> Image.Image:
    """No cutout: place full photo on contrasting mat with thick border feel."""
    rgb = rgb.convert("RGB")
    # Trim near-edge padding
    w, h = rgb.size
    # Mild auto-contrast so animal pops
    rgb = ImageOps.autocontrast(rgb, cutoff=1)
    canvas = Image.new("RGB", (SIZE, SIZE), bg)
    avail = int(SIZE * (1.0 - 2 * MARGIN))
    scale = min(avail / w, avail / h) * 1.02
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
    # Soft rounded "photo card" with contrasting mat already as canvas
    ox, oy = (SIZE - nw) // 2, (SIZE - nh) // 2
    # Draw subtle inner frame in opposite tone
    frame = Image.new("RGB", (nw + 16, nh + 16), (255, 255, 255) if sum(bg) < 200 else (20, 20, 20))
    canvas.paste(frame, (ox - 8, oy - 8))
    canvas.paste(resized, (ox, oy))
    return ImageEnhance.Contrast(canvas).enhance(1.04)


def process_one(path: Path) -> None:
    rgb = Image.open(path).convert("RGB")
    luma = center_luma(rgb)
    bg = pick_bg(luma)
    print(f"{path.stem}: luma={luma:.0f} bg={bg}")
    cut = try_cutout(rgb)
    if cut is not None:
        # Recompute bg from subject pixels only
        # Approximate: use opaque pixels
        alpha = cut.getchannel("A")
        mask = alpha.point(lambda a: 255 if a > 40 else 0)
        subject_rgb = Image.new("RGB", cut.size, (128, 128, 128))
        subject_rgb.paste(cut.convert("RGB"), mask=mask)
        # Estimate luma where mask is white
        small_a = mask.resize((64, 64), Image.Resampling.BOX)
        small_g = ImageOps.grayscale(subject_rgb.resize((64, 64)))
        vals = []
        for a, g in zip(small_a.getdata(), small_g.getdata()):
            if a > 128:
                vals.append(g)
        if vals:
            bg = pick_bg(sum(vals) / len(vals))
            print(f"  cutout luma={sum(vals)/len(vals):.0f} bg={bg}")
        out = compose_rgba(cut, bg)
    else:
        out = compose_fallback(rgb, bg)
    out.save(path, format="PNG", optimize=True)


def main() -> None:
    files = sorted(OUT.glob("*.png"))
    print(f"Contrast recompose {len(files)} animals")
    for i, path in enumerate(files):
        print(f"[{i+1}/{len(files)}] ", end="")
        process_one(path)
    print("Done.")


if __name__ == "__main__":
    main()
