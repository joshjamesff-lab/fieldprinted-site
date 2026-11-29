"""Contact sheet of the brand kit for checking. Usage: python3 -I kit_preview.py <kit_dir> <out_png>"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

KIT, OUT = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUT), "kitpng")
os.makedirs(TMP, exist_ok=True)


def render(rel, width):
    png = os.path.join(TMP, rel.replace("/", "__")[:-4] + f"_{width}.png")
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", png, os.path.join(KIT, rel)], check=True)
    return Image.open(png).convert("RGBA")


def tile(img, bg):
    t = Image.new("RGBA", (img.width + 24, img.height + 24), bg)
    t.paste(img, (12, 12), img)
    return t


rows = [
    [("banner/field-printed_banner_safe-area-guide.svg", 900, "#1C1F1D")],
    [("logo/field-printed_logo.svg", 560, "#1C1F1D"), ("logo/field-printed_logo-stacked.svg", 220, "#1C1F1D"),
     ("logo/field-printed_icon.svg", 200, "#1C1F1D"), ("logo/field-printed_logo_black.svg", 420, "#FFFFFF")],
    [("icons/format_tat-or-not.svg", 170, "#1C1F1D"), ("icons/format_field-kit.svg", 170, "#1C1F1D"),
     ("icons/format_fix-it.svg", 170, "#1C1F1D"), ("icons/format_under-two-hours.svg", 170, "#1C1F1D"),
     ("art/field-printed_nozzle.svg", 170, "#1C1F1D"),
     ("icons/format_fix-it_black.svg", 90, "#FFFFFF"), ("icons/format_under-two-hours_black.svg", 90, "#FFFFFF")],
    [("stamps/stamp_passed.svg", 300, "#1C1F1D"), ("stamps/stamp_bin.svg", 220, "#1C1F1D"),
     ("templates/spec-tag_editable.svg", 420, "#1C1F1D")],
    [("templates/thumbnail_template.svg", 640, "#1C1F1D"), ("icons/format_tat-or-not.svg", 48, "#1C1F1D"),
     ("icons/format_field-kit.svg", 48, "#1C1F1D"), ("icons/format_fix-it.svg", 48, "#1C1F1D"),
     ("icons/format_under-two-hours.svg", 48, "#1C1F1D")],
]

sheet = Image.new("RGBA", (1900, 2200), (120, 120, 120, 255))
y = 16
for row in rows:
    x = 16
    hmax = 0
    for rel, w, bg in row:
        t = tile(render(rel, w), bg)
        sheet.paste(t, (x, y), t)
        x += t.width + 16
        hmax = max(hmax, t.height)
    y += hmax + 16
sheet.crop((0, 0, 1900, y)).convert("RGB").save(OUT)
print(OUT)
