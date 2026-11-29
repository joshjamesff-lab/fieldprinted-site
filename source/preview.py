"""Render every SVG in <svg_dir> to PNG and tile them onto one contact sheet.

Usage: python3 -I preview.py <svg_dir> <out_png>
Also tests the icons at 98, 48, 24 px inside a circle crop (YouTube avatar).
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUT), "png")
os.makedirs(TMP, exist_ok=True)


def render(svg, width):
    png = os.path.join(TMP, f"{os.path.basename(svg)[:-4]}_{width}.png")
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", png, svg], check=True)
    return Image.open(png).convert("RGBA")


def circle_crop(img, size):
    img = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


files = sorted(f for f in os.listdir(SRC) if f.endswith(".svg"))
rows = []
for concept in ("concept-1", "concept-2", "concept-3"):
    group = [f for f in files if f.startswith(concept)]
    rows.append(group)

sheet = Image.new("RGBA", (2000, 1500), (255, 255, 255, 255))
y = 20
for group in rows:
    x = 20
    icon = next(f for f in group if f.endswith("_icon.svg"))
    word = next(f for f in group if f.endswith("_wordmark.svg"))
    one = next(f for f in group if f.endswith("_one-colour.svg"))
    im_word = render(os.path.join(SRC, word), 900)
    sheet.paste(im_word, (x, y), im_word)
    im_one = render(os.path.join(SRC, one), 640)
    sheet.paste(im_one, (x + 920, y), im_one)
    big = render(os.path.join(SRC, icon), 256)
    sheet.paste(big, (x + 1580, y), big)
    # avatar tests
    ty = y + 280
    tx = x + 1580
    for s in (98, 48, 24):
        c = circle_crop(big, s)
        sheet.paste(c, (tx, ty), c)
        tx += s + 12
    y += max(im_word.height, im_one.height, 400) + 40

sheet = sheet.crop((0, 0, 2000, y))
sheet.convert("RGB").save(OUT)
print(OUT, sheet.size)
