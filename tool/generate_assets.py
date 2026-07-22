"""Generate 36 animal puzzle images (1024x1024) and a short victory WAV."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ANIMALS_DIR = ROOT / "assets" / "images" / "animals"
AUDIO_DIR = ROOT / "assets" / "audio"

ANIMALS = [
    ("europe_fox", "Fox", "Лисица", (255, 140, 66), (255, 224, 178), "🦊"),
    ("europe_rabbit", "Rabbit", "Кролик", (236, 239, 241), (207, 216, 220), "🐰"),
    ("europe_squirrel", "Squirrel", "Белка", (255, 167, 38), (255, 224, 130), "🐿️"),
    ("europe_bison", "Bison", "Зубр", (121, 85, 72), (188, 170, 164), "🦬"),
    ("europe_wolf", "Wolf", "Волк", (120, 144, 156), (176, 190, 197), "🐺"),
    ("europe_mink", "Mink", "Норка", (141, 110, 99), (215, 204, 200), "🦦"),
    ("asia_tiger", "Tiger", "Тигр", (255, 112, 67), (255, 204, 128), "🐯"),
    ("asia_moose", "Moose", "Лось", (141, 110, 99), (188, 170, 164), "🫎"),
    ("asia_brown_bear", "Brown bear", "Медведь", (121, 85, 72), (215, 204, 200), "🐻"),
    ("asia_panda", "Panda", "Панда", (66, 66, 66), (245, 245, 245), "🐼"),
    ("asia_snow_leopard", "Snow leopard", "Барс", (176, 190, 197), (236, 239, 241), "🐆"),
    ("asia_antelope", "Antelope", "Антилопа", (255, 183, 77), (255, 224, 178), "🦌"),
    ("africa_lion", "Lion", "Лев", (255, 179, 0), (255, 236, 179), "🦁"),
    ("africa_elephant", "Elephant", "Слон", (144, 164, 174), (207, 216, 220), "🐘"),
    ("africa_giraffe", "Giraffe", "Жираф", (255, 193, 7), (255, 249, 196), "🦒"),
    ("africa_zebra", "Zebra", "Зебра", (33, 33, 33), (245, 245, 245), "🦓"),
    ("africa_hippopotamus", "Hippo", "Бегемот", (120, 144, 156), (176, 190, 197), "🦛"),
    ("africa_gorilla", "Gorilla", "Горилла", (66, 66, 66), (158, 158, 158), "🦍"),
    ("australia_kangaroo", "Kangaroo", "Кенгуру", (255, 152, 0), (255, 224, 178), "🦘"),
    ("australia_koala", "Koala", "Коала", (158, 158, 158), (224, 224, 224), "🐨"),
    ("australia_platypus", "Platypus", "Утконос", (100, 149, 168), (179, 229, 252), "🦫"),
    ("australia_quokka", "Quokka", "Квокка", (188, 170, 164), (255, 224, 178), "😊"),
    ("australia_crocodile", "Crocodile", "Крокодил", (104, 159, 56), (197, 225, 165), "🐊"),
    ("australia_dingo", "Dingo", "Динго", (255, 138, 101), (255, 204, 188), "🐕"),
    ("north_america_raccoon", "Raccoon", "Енот", (117, 117, 117), (224, 224, 224), "🦝"),
    ("north_america_deer", "Deer", "Олень", (161, 136, 127), (215, 204, 200), "🦌"),
    ("north_america_cougar", "Cougar", "Пума", (255, 167, 38), (255, 224, 178), "🐈"),
    ("north_america_beaver", "Beaver", "Бобр", (141, 110, 99), (188, 170, 164), "🦫"),
    ("north_america_grizzly", "Grizzly", "Гризли", (93, 64, 55), (188, 170, 164), "🐻"),
    ("north_america_coyote", "Coyote", "Койот", (255, 183, 77), (255, 224, 178), "🐺"),
    ("south_america_anteater", "Anteater", "Муравьед", (161, 136, 127), (215, 204, 200), "🐜"),
    ("south_america_jaguar", "Jaguar", "Ягуар", (255, 143, 0), (255, 224, 130), "🐆"),
    ("south_america_capybara", "Capybara", "Капибара", (188, 170, 164), (255, 224, 178), "🐹"),
    ("south_america_sloth", "Sloth", "Ленивец", (161, 136, 127), (215, 204, 200), "🦥"),
    ("south_america_llama", "Llama", "Лама", (255, 224, 178), (255, 236, 179), "🦙"),
    ("south_america_armadillo", "Armadillo", "Броненосец", (158, 158, 158), (224, 224, 224), "armadillo"),
]


def load_fonts():
    emoji_font = None
    text_font = None
    for path in (
        "C:/Windows/Fonts/seguiemj.ttf",
        "C:/Windows/Fonts/seguisym.ttf",
    ):
        try:
            emoji_font = ImageFont.truetype(path, 420)
            break
        except OSError:
            continue

    for path in (
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/tahoma.ttf",
    ):
        try:
            text_font = ImageFont.truetype(path, 64)
            break
        except OSError:
            continue

    if text_font is None:
        text_font = ImageFont.load_default()
    return emoji_font, text_font


def draw_background(draw: ImageDraw.ImageDraw, size: int, c1, c2) -> None:
    for y in range(size):
        t = y / (size - 1)
        r = int(c1[0] * (1 - t) + c2[0] * t)
        g = int(c1[1] * (1 - t) + c2[1] * t)
        b = int(c1[2] * (1 - t) + c2[2] * t)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    # Soft decorative blobs for puzzle variety.
    for cx, cy, rad, alpha in [
        (220, 260, 180, 55),
        (780, 720, 220, 45),
        (860, 240, 140, 40),
        (180, 820, 160, 40),
    ]:
        overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.ellipse(
            (cx - rad, cy - rad, cx + rad, cy + rad),
            fill=(255, 255, 255, alpha),
        )
        # Caller composites later via paste.


def make_animal_image(
    filename: str,
    en: str,
    ru: str,
    c1,
    c2,
    emoji: str,
    emoji_font,
    text_font,
) -> Image.Image:
    size = 1024
    img = Image.new("RGB", (size, size))
    draw = ImageDraw.Draw(img)
    draw_background(draw, size, c1, c2)

    # Decorative circles for unique puzzle texture.
    for cx, cy, rad, fill in [
        (220, 260, 180, (*c2,)),
        (780, 720, 220, (*[(min(255, x + 20)) for x in c1],)),
        (860, 240, 140, (255, 255, 255)),
        (180, 820, 160, (255, 255, 255)),
    ]:
        draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=fill)

    # Center circle frame.
    frame = (180, 180, 844, 844)
    draw.ellipse(frame, fill=(255, 255, 255))
    draw.ellipse((200, 200, 824, 824), fill=c1)

    if emoji_font is not None and emoji != "armadillo":
        bbox = draw.textbbox((0, 0), emoji, font=emoji_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(
            ((size - tw) / 2, (size - th) / 2 - 40),
            emoji,
            font=emoji_font,
            embedded_color=True,
        )
    else:
        # Fallback stylized armadillo / generic animal body.
        draw.ellipse((340, 420, 700, 700), fill=c2)
        draw.ellipse((420, 320, 620, 520), fill=c2)
        draw.rectangle((300, 540, 760, 620), fill=(120, 120, 120))
        for x in range(340, 720, 60):
            draw.line((x, 540, x, 620), fill=(80, 80, 80), width=3)

    # Labels under the circle for kids / localization preview.
    for text, y in ((en, 880), (ru, 950)):
        bbox = draw.textbbox((0, 0), text, font=text_font)
        tw = bbox[2] - bbox[0]
        draw.text(((size - tw) / 2, y - 30), text, font=text_font, fill=(62, 39, 35))

    # Grid hint lines (subtle) so pieces look distinct when scrambled.
    for i in range(1, 4):
        x = size * i / 4
        draw.line([(x, 0), (x, size)], fill=(255, 255, 255, ), width=2)
    for i in range(1, 3):
        y = size * i / 3
        draw.line([(0, y), (size, y)], fill=(255, 255, 255), width=2)

    return img


def tone(freq: float, duration: float, volume: float = 0.35, rate: int = 22050):
    n = int(rate * duration)
    samples = []
    for i in range(n):
        t = i / rate
        # Soft envelope
        env = min(1.0, i / (rate * 0.02), (n - i) / (rate * 0.05))
        val = env * volume * math.sin(2 * math.pi * freq * t)
        # Add a little harmonic sparkle
        val += env * volume * 0.25 * math.sin(4 * math.pi * freq * t)
        samples.append(int(max(-1, min(1, val)) * 32767))
    return samples


def write_victory_wav(path: Path) -> None:
    rate = 22050
    # Cheerful fanfare-ish arpeggio + applause-ish noise burst.
    melody = [
        (523.25, 0.18),
        (659.25, 0.18),
        (783.99, 0.18),
        (1046.5, 0.35),
        (783.99, 0.15),
        (1046.5, 0.45),
    ]
    samples: list[int] = []
    for freq, dur in melody:
        samples.extend(tone(freq, dur, volume=0.4, rate=rate))
        samples.extend([0] * int(rate * 0.04))

    # Soft "applause" noise
    import random

    random.seed(42)
    for i in range(int(rate * 0.9)):
        env = math.sin(math.pi * i / (rate * 0.9))
        noise = (random.random() * 2 - 1) * 0.12 * env
        samples.append(int(noise * 32767))

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(b"".join(struct.pack("<h", s) for s in samples))


def main() -> None:
    ANIMALS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    emoji_font, text_font = load_fonts()

    for filename, en, ru, c1, c2, emoji in ANIMALS:
        img = make_animal_image(filename, en, ru, c1, c2, emoji, emoji_font, text_font)
        out = ANIMALS_DIR / f"{filename}.png"
        img.save(out, format="PNG", optimize=True)
        print(f"wrote {out.name}")

    victory = AUDIO_DIR / "victory.wav"
    write_victory_wav(victory)
    print(f"wrote {victory.name}")
    print(f"done: {len(ANIMALS)} images + audio")


if __name__ == "__main__":
    main()
