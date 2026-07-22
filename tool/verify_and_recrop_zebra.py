from pathlib import Path
from PIL import Image

OUT = Path("assets/images/animals")
USER_ZEBRA = Path(
    r"C:\Users\Иван\.cursor\projects\c-Users-Projects-animal-puzzle\assets"
    r"\c__Users______AppData_Roaming_Cursor_User_workspaceStorage_empty-window_"
    r"images_1f3f7a4c462e43daafe304cebc0c1ec2-b46a096f-e0fa-47d0-924c-967590ff3d8c.png"
)

img = Image.open(USER_ZEBRA).convert("RGB")
w, h = img.size
# Tight crop: remove sky + lower grass so zebra fills ~90%
left = int(w * 0.12)
right = int(w * 0.88)
top = int(h * 0.22)
bottom = int(h * 0.88)
cropped = img.crop((left, top, right, bottom))
cw, ch = cropped.size
side = min(cw, ch)
x0 = (cw - side) // 2
y0 = (ch - side) // 2
square = cropped.crop((x0, y0, x0 + side, y0 + side))
out = square.resize((1024, 1024), Image.Resampling.LANCZOS)
path = OUT / "africa_zebra.png"
out.save(path, format="PNG", optimize=True)
print("zebra", path.stat().st_size, out.size)

# verify all
bad = []
for p in sorted(OUT.glob("*.png")):
    im = Image.open(p)
    size_ok = im.size == (1024, 1024)
    bytes_ok = p.stat().st_size > 400000
    status = "OK" if size_ok and bytes_ok else "BAD"
    print(status, p.name, im.size, p.stat().st_size)
    if status == "BAD":
        bad.append(p.name)
print("TOTAL", len(list(OUT.glob("*.png"))), "BAD", bad)
