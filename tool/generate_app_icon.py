"""Generate blue-green GEO Pazl app icon + Android/iOS launcher assets."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "branding"
ANDROID_RES = ROOT / "android" / "app" / "src" / "main" / "res"
IOS_APPICON = (
    ROOT
    / "ios"
    / "Runner"
    / "Assets.xcassets"
    / "AppIcon.appiconset"
)

# Brand: blue → teal/green
BLUE = (41, 182, 246)
GREEN = (38, 198, 168)
INK = (31, 58, 58)
CREAM = (232, 248, 245)


def make_master(size: int = 1024) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    margin = int(size * 0.06)
    radius = int(size * 0.22)

    for i in range(18):
        t = i / 17
        color = tuple(int(BLUE[j] * (1 - t) + GREEN[j] * t) for j in range(3)) + (255,)
        pad = margin + i * 2
        draw.rounded_rectangle(
            (pad, pad, size - pad, size - pad),
            radius=radius,
            fill=color,
        )

    inner = int(size * 0.17)
    draw.rounded_rectangle(
        (inner, inner, size - inner, size - inner),
        radius=int(size * 0.16),
        fill=CREAM + (255,),
    )

    # Soft globe ring
    cx, cy = size // 2, int(size * 0.44)
    r = int(size * 0.18)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLUE + (255,))
    draw.ellipse(
        (cx - int(r * 0.72), cy - int(r * 0.72), cx + int(r * 0.72), cy + int(r * 0.72)),
        fill=GREEN + (255,),
    )
    # latitude lines
    draw.arc(
        (cx - r + 6, cy - int(r * 0.35), cx + r - 6, cy + int(r * 0.35)),
        0,
        360,
        fill=CREAM + (220,),
        width=max(3, size // 120),
    )
    draw.line((cx, cy - r + 4, cx, cy + r - 4), fill=CREAM + (200,), width=max(3, size // 140))

    # Puzzle tab hint under globe
    piece = int(size * 0.16)
    tab = int(size * 0.045)
    px0, py0 = cx - piece // 2, int(size * 0.62)
    draw.rounded_rectangle(
        (px0, py0, px0 + piece, py0 + piece),
        radius=int(size * 0.03),
        fill=(38, 166, 154, 255),
    )
    draw.ellipse(
        (cx - tab, py0 - tab, cx + tab, py0 + tab),
        fill=(38, 166, 154, 255),
    )

    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", int(size * 0.11))
    except OSError:
        font = ImageFont.load_default()
    label = "GEO"
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((size - tw) / 2, size * 0.78),
        label,
        font=font,
        fill=INK + (255,),
    )

    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        (margin + 8, margin + 16, size - margin + 8, size - margin + 16),
        radius=radius,
        fill=(0, 0, 0, 40),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    return Image.alpha_composite(shadow, img)


def save_android(master: Image.Image) -> None:
    dens = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in dens.items():
        d = ANDROID_RES / folder
        d.mkdir(parents=True, exist_ok=True)
        master.resize((px, px), Image.Resampling.LANCZOS).save(d / "ic_launcher.png")
        master.resize((px, px), Image.Resampling.LANCZOS).save(
            d / "ic_launcher_foreground.png"
        )


def write_adaptive_xml() -> None:
    anydpi = ANDROID_RES / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    (anydpi / "ic_launcher.xml").write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
""",
        encoding="utf-8",
    )
    values = ANDROID_RES / "values"
    values.mkdir(parents=True, exist_ok=True)
    colors = values / "colors.xml"
    if colors.exists():
        text = colors.read_text(encoding="utf-8")
        if "ic_launcher_background" in text:
            import re

            text = re.sub(
                r'<color name="ic_launcher_background">.*?</color>',
                '<color name="ic_launcher_background">#29B6F6</color>',
                text,
            )
            colors.write_text(text, encoding="utf-8")
        else:
            colors.write_text(
                text.replace(
                    "</resources>",
                    '    <color name="ic_launcher_background">#29B6F6</color>\n</resources>',
                ),
                encoding="utf-8",
            )
    else:
        colors.write_text(
            """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#29B6F6</color>
</resources>
""",
            encoding="utf-8",
        )


def save_ios(master: Image.Image) -> None:
    sizes = {
        "Icon-App-20x20@1x.png": 20,
        "Icon-App-20x20@2x.png": 40,
        "Icon-App-20x20@3x.png": 60,
        "Icon-App-29x29@1x.png": 29,
        "Icon-App-29x29@2x.png": 58,
        "Icon-App-29x29@3x.png": 87,
        "Icon-App-40x40@1x.png": 40,
        "Icon-App-40x40@2x.png": 80,
        "Icon-App-40x40@3x.png": 120,
        "Icon-App-60x60@2x.png": 120,
        "Icon-App-60x60@3x.png": 180,
        "Icon-App-76x76@1x.png": 76,
        "Icon-App-76x76@2x.png": 152,
        "Icon-App-83.5x83.5@2x.png": 167,
        "Icon-App-1024x1024@1x.png": 1024,
    }
    IOS_APPICON.mkdir(parents=True, exist_ok=True)
    rgb = master.convert("RGB")
    for name, px in sizes.items():
        rgb.resize((px, px), Image.Resampling.LANCZOS).save(IOS_APPICON / name)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    master = make_master(1024)
    master.save(ASSETS / "app_icon.png")
    master.convert("RGB").save(ASSETS / "app_icon_1024.png")
    save_android(master)
    write_adaptive_xml()
    save_ios(master)
    print("Icons generated:", ASSETS / "app_icon.png")


if __name__ == "__main__":
    main()
