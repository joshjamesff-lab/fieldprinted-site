"""Build Field Printed logo concepts as clean, font-free SVGs.

Usage: python3 -I build.py <font_dir> <out_dir>
Every letter is converted to an outline and every knock-out is a real hole
(boolean difference), so each file is plain <path> elements only.
"""
import os
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from pathops import Path, PathOp, op

FONT_DIR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# Brand palette (from the brand book)
BLACK = "#1C1F1D"
PAPER = "#EEE9DD"
OLIVE = "#5A6332"
COYOTE = "#B39B70"
YELLOW = "#F4C21B"

K = 0.5522847498  # cubic circle constant


# ---------- geometry helpers ----------
def poly(pts):
    p = Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return p


def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def rrect(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    p = Path()
    pen = p.getPen()
    k = r * K
    pen.moveTo((x + r, y))
    pen.lineTo((x + w - r, y))
    pen.curveTo((x + w - r + k, y), (x + w, y + r - k), (x + w, y + r))
    pen.lineTo((x + w, y + h - r))
    pen.curveTo((x + w, y + h - r + k), (x + w - r + k, y + h), (x + w - r, y + h))
    pen.lineTo((x + r, y + h))
    pen.curveTo((x + r - k, y + h), (x, y + h - r + k), (x, y + h - r))
    pen.lineTo((x, y + r))
    pen.curveTo((x, y + r - k), (x + r - k, y), (x + r, y))
    pen.closePath()
    return p


def circle(cx, cy, r):
    p = Path()
    pen = p.getPen()
    k = r * K
    pen.moveTo((cx + r, cy))
    pen.curveTo((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))
    pen.curveTo((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))
    pen.curveTo((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))
    pen.curveTo((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))
    pen.closePath()
    return p


def union(*paths):
    out = Path()
    for p in paths:
        out = op(out, p, PathOp.UNION)
    return out


def diff(a, *bs):
    for b in bs:
        a = op(a, b, PathOp.DIFFERENCE)
    return a


def xform(p, a=1, b=0, c=0, d=1, e=0, f=0):
    out = Path()
    p.draw(TransformPen(out.getPen(), (a, b, c, d, e, f)))
    return out


def move(p, dx, dy):
    return xform(p, e=dx, f=dy)


def scale_about(p, s, ox=0, oy=0):
    # scale by s, then translate so (0,0) lands on (ox, oy)
    return xform(p, s, 0, 0, s, ox, oy)


def bounds(p):
    return p.bounds  # (xmin, ymin, xmax, ymax)


def points(p):
    from fontTools.pens.recordingPen import RecordingPen
    rec = RecordingPen()
    p.draw(rec)
    pts = []
    for _, args in rec.value:
        pts.extend(args)
    return pts


def fit_icon(parts, radius=214, cx=256, cy=256):
    """Scale and centre a mark so its farthest point sits `radius` from the
    centre: fills the YouTube circle crop without touching its edge."""
    whole = union(*parts)
    b = bounds(whole)
    mx, my = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    rmax = max(((x - mx) ** 2 + (y - my) ** 2) ** 0.5 for x, y in points(whole))
    s = radius / rmax
    return [xform(p, s, 0, 0, s, cx - mx * s, cy - my * s) for p in parts]


def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def d_of(p):
    pen = SVGPathPen(None, ntos=num)
    p.draw(pen)
    return pen.getCommands()


# ---------- type ----------
class Font:
    def __init__(self, filename):
        path = os.path.join(FONT_DIR, filename)
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        self.cap = self.tt["OS/2"].sCapHeight
        with open(path, "rb") as fh:
            face = hb.Face(fh.read())
        self.hb = hb.Font(face)

    def size_for_cap(self, cap_px):
        return cap_px * self.upem / self.cap

    def text(self, s, cap_px, x, baseline, tracking=0.0):
        """Outline `s` with its cap height = cap_px. Returns (Path, width)."""
        size = self.size_for_cap(cap_px)
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": False})
        sc = size / self.upem
        out = Path()
        cx = x
        infos, poss = buf.glyph_infos, buf.glyph_positions
        for i, (info, pos) in enumerate(zip(infos, poss)):
            rec = DecomposingRecordingPen(self.gs)
            self.gs[self.order[info.codepoint]].draw(rec)
            g = Path()
            rec.replay(TransformPen(g.getPen(), (sc, 0, 0, -sc, cx + pos.x_offset * sc, baseline - pos.y_offset * sc)))
            out = op(out, g, PathOp.UNION)
            cx += pos.x_advance * sc
            if i < len(infos) - 1:
                cx += tracking * size
        return out, cx - x


STENCIL = Font("BigShouldersStencilDisplay-Black.ttf")
BARLOW = Font("BarlowCondensed-ExtraBold.ttf")
MONO = Font("IBMPlexMono-Bold.ttf")


def ink_width(p):
    b = bounds(p)
    return b[2] - b[0]


# ---------- SVG output ----------
def write_svg(name, w, h, layers, title, bg=None):
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(w)} {num(h)}" width="{num(w)}" height="{num(h)}">',
        f"  <title>{title}</title>",
    ]
    if bg:
        lines.append(f'  <rect width="{num(w)}" height="{num(h)}" fill="{bg}"/>')
    for path, fill in layers:
        lines.append(f'  <path fill="{fill}" d="{d_of(path)}"/>')
    lines.append("</svg>")
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write("\n".join(lines) + "\n")


# =====================================================================
# Concept 1 - Inspection Tag
# A kit inspection tag (chamfered end + eyelet) with a stencil FP knocked out.
# Stencil bridges mean the letters can be cut straight through a printed tag.
# =====================================================================
TAG_W = 304  # tag width on the 512 design grid


def c1_parts():
    """Tag outline, eyelet and FP letters as separate shapes on the 512 grid."""
    w, h, c = TAG_W, 188, 50
    x0, y0 = 256 - w / 2, 256 - h / 2
    tag = poly([
        (x0 + c, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + c, y0 + h),
        (x0, y0 + h - c), (x0, y0 + c),
    ])
    eyelet = circle(x0 + 44, 256, 17)
    cap = 116
    fp, _ = STENCIL.text("FP", cap, 0, 0, tracking=0.04)
    b = bounds(fp)
    area_l, area_r = x0 + 84, x0 + w - 26
    fp = move(fp, (area_l + area_r) / 2 - (b[0] + b[2]) / 2, 256 + cap / 2)
    return tag, eyelet, fp


def c1_mark():
    """Return the tag (with FP + eyelet as holes) on a 512 grid, centred on 256."""
    w, h, c = 304, 188, 50
    x0, y0 = 256 - w / 2, 256 - h / 2
    tag = poly([
        (x0 + c, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + c, y0 + h),
        (x0, y0 + h - c), (x0, y0 + c),
    ])
    eyelet = circle(x0 + 44, 256, 17)
    cap = 116
    fp, _ = STENCIL.text("FP", cap, 0, 0, tracking=0.04)
    b = bounds(fp)
    area_l, area_r = x0 + 84, x0 + w - 26
    fx = (area_l + area_r) / 2 - (b[0] + b[2]) / 2
    fy = 256 + cap / 2
    fp = move(fp, fx, fy)
    return diff(tag, eyelet, fp)


def c1_files():
    tag = c1_mark()
    (icon_tag,) = fit_icon([tag])
    write_svg("concept-1-tag_icon.svg", 512, 512, [(icon_tag, YELLOW)],
              "Field Printed - Concept 1 Inspection Tag - icon", bg=BLACK)
    write_svg("concept-1-tag_icon-one-colour.svg", 512, 512, [(icon_tag, BLACK)],
              "Field Printed - Concept 1 Inspection Tag - icon, one colour")

    # lockup: tag + stencil wordmark
    cap = 100
    word, _ = STENCIL.text("FIELD PRINTED", cap, 0, 0, tracking=0.07)
    tb = bounds(tag)
    s = (cap * 1.62) / (tb[3] - tb[1])
    icon = scale_about(move(tag, -tb[0], -tb[1]), s)
    ib = bounds(icon)
    pad, gap = 72, 40
    ih = ib[3] - ib[1]
    H = ih + pad * 2
    icon = move(icon, pad, pad)
    wb = bounds(word)
    word = move(word, pad + (ib[2] - ib[0]) + gap - wb[0], pad + ih / 2 + cap / 2)
    W = bounds(word)[2] + pad
    write_svg("concept-1-tag_wordmark.svg", W, H, [(icon, YELLOW), (word, PAPER)],
              "Field Printed - Concept 1 Inspection Tag - wordmark", bg=BLACK)
    write_svg("concept-1-tag_one-colour.svg", W, H, [(icon, BLACK), (word, BLACK)],
              "Field Printed - Concept 1 Inspection Tag - one colour")


# =====================================================================
# Concept 2 - Layer Field
# A hill built from print layers on a build plate; the top layer is the one
# being printed now. The name, drawn.
# =====================================================================
# Two rolling hills built as print layers: segments per layer, bottom up.
# The last layer is the one being printed now (Tag Yellow).
LAYERS = [
    [(92, 420)],
    [(110, 404)],
    [(130, 302), (328, 388)],
    [(156, 272), (346, 372)],
    [(186, 244)],
]


def hills():
    """Smooth two-hill silhouette on a baseline at y=372."""
    p = Path()
    pen = p.getPen()
    pen.moveTo((64, 372))
    pen.curveTo((120, 372), (150, 168), (206, 168))   # up to the big hill
    pen.curveTo((262, 168), (282, 302), (318, 302))   # down to the saddle
    pen.curveTo((340, 302), (352, 240), (376, 240))   # up the small hill
    pen.curveTo((404, 240), (420, 372), (448, 372))   # down to the ground
    pen.closePath()
    return p


def c2_parts():
    """Slice the hills into print layers; the top layer is the one printing now."""
    land = hills()
    lh, gap = 28, 9
    bands = []
    yb = 372
    while yb > 150:
        band = op(land, rect(0, yb - lh, 512, lh), PathOp.INTERSECTION)
        bands.append(band)
        yb -= lh + gap
    plate = rrect(52, 384, 408, 13, 6.5)
    body = union(*bands[:-1])
    top = bands[-1]
    return plate, body, top


def slice_word(word, baseline, cap):
    """Cut two thin 'layer lines' through a wordmark."""
    b = bounds(word)
    t = cap * 0.05
    cuts = [rect(b[0] - 5, baseline - cap * f - t / 2, b[2] - b[0] + 10, t) for f in (0.34, 0.68)]
    return diff(word, *cuts)


def c2_files():
    plate, body, top = c2_parts()
    ip, ib_, it = fit_icon([plate, body, top])
    write_svg("concept-2-layers_icon.svg", 512, 512,
              [(ip, PAPER), (ib_, COYOTE), (it, YELLOW)],
              "Field Printed - Concept 2 Layer Field - icon", bg=BLACK)
    write_svg("concept-2-layers_icon-one-colour.svg", 512, 512, [(union(ip, ib_, it), BLACK)],
              "Field Printed - Concept 2 Layer Field - icon, one colour")

    cap = 104
    field, fw = BARLOW.text("FIELD", cap, 0, 0, tracking=0.045)
    printed, _ = BARLOW.text("PRINTED", cap, fw + cap * 0.34, 0, tracking=0.045)
    word = union(field, printed)
    whole = union(plate, body, top)
    gb = bounds(whole)
    s = (cap * 1.5) / (gb[3] - gb[1])
    parts = [scale_about(move(p, -gb[0], -gb[1]), s) for p in (plate, body, top)]
    ib = bounds(union(*parts))
    pad, gap = 72, 44
    ih = ib[3] - ib[1]
    H = ih + pad * 2
    parts = [move(p, pad, pad) for p in parts]
    # sit the wordmark baseline on the build plate's top edge
    plate_top = bounds(parts[0])[1]
    wb = bounds(word)
    tx = pad + (ib[2] - ib[0]) + gap - wb[0]
    field, printed = move(field, tx, plate_top), move(printed, tx, plate_top)
    word = union(field, printed)
    W = bounds(word)[2] + pad
    write_svg("concept-2-layers_wordmark.svg", W, H,
              [(parts[0], PAPER), (parts[1], COYOTE), (parts[2], YELLOW), (field, COYOTE), (printed, PAPER)],
              "Field Printed - Concept 2 Layer Field - wordmark", bg=BLACK)
    write_svg("concept-2-layers_one-colour.svg", W, H,
              [(union(*parts), BLACK), (word, BLACK)],
              "Field Printed - Concept 2 Layer Field - one colour")


# =====================================================================
# Concept 3 - Nozzle Pin
# A brass hotend nozzle that doubles as a map pin, laying the line it was
# dropped on: printed, in the field.
# =====================================================================
def c3_nozzle():
    """Nozzle on the 512 grid with its tip at (256, 0) later moved; returns (nozzle, tip_xy)."""
    # shank with thread notches cut into its sides (stays one solid shape when small)
    shank = rect(220, 98, 72, 58)
    notches = []
    for ny in (114, 136):
        notches.append(poly([(214, ny - 9), (230, ny), (214, ny + 9)]))
        notches.append(poly([(298, ny - 9), (282, ny), (298, ny + 9)]))
    shank = diff(shank, *notches)
    # hex body with chamfered corners
    bx, by, bw, bh, c = 150, 154, 212, 108, 18
    body = poly([
        (bx + c, by), (bx + bw - c, by), (bx + bw, by + c), (bx + bw, by + bh - c),
        (bx + bw - c, by + bh), (bx + c, by + bh), (bx, by + bh - c), (bx, by + c),
    ])
    cone = poly([(180, by + bh - 1), (332, by + bh - 1), (264, 372), (248, 372)])
    hole = circle(256, by + bh / 2, 30)
    nozzle = diff(union(shank, body, cone), hole)
    return nozzle, (256, 372)


def c3_icon_parts():
    nozzle, (tx, ty) = c3_nozzle()
    bead = rrect(118, ty + 20, tx + 8 - 118, 18, 9)
    allb = bounds(union(nozzle, bead))
    dx = 256 - (allb[0] + allb[2]) / 2
    dy = 256 - (allb[1] + allb[3]) / 2
    return move(nozzle, dx, dy), move(bead, dx, dy)


def c3_files():
    nozzle, bead = fit_icon(list(c3_icon_parts()))
    write_svg("concept-3-nozzle_icon.svg", 512, 512, [(nozzle, YELLOW), (bead, PAPER)],
              "Field Printed - Concept 3 Nozzle Pin - icon", bg=BLACK)
    write_svg("concept-3-nozzle_icon-one-colour.svg", 512, 512, [(union(nozzle, bead), BLACK)],
              "Field Printed - Concept 3 Nozzle Pin - icon, one colour")

    # lockup: wordmark on the left, nozzle on the right, its printed line running under the name
    cap = 92
    word, _ = MONO.text("FIELD PRINTED", cap, 0, 0, tracking=-0.03)
    noz, (tx, ty) = c3_nozzle()
    nb = bounds(noz)
    s = (cap * 1.95) / (nb[3] - nb[1])
    noz = scale_about(move(noz, -tx, -ty), s)  # tip now at (0,0)
    pad = 72
    bead_h = 18 * s * 1.1
    gap_tip = 20 * s
    nz_b = bounds(noz)
    nz_h = nz_b[3] - nz_b[1]
    # vertical stack: nozzle top .. tip .. gap .. bead
    top_y = pad
    tip_y = top_y + nz_h
    bead_y = tip_y + gap_tip
    H = bead_y + bead_h + pad
    baseline = bead_y - cap * 0.36
    wb = bounds(word)
    word = move(word, pad - wb[0], baseline)
    wb = bounds(word)
    tip_x = wb[2] + 46 - nz_b[0]  # nozzle's left edge sits 46 right of the text
    noz = move(noz, tip_x, tip_y)
    bead = rrect(pad, bead_y, tip_x + 8 * s - pad, bead_h, bead_h / 2)
    W = bounds(noz)[2] + pad
    write_svg("concept-3-nozzle_wordmark.svg", W, H,
              [(noz, YELLOW), (bead, PAPER), (word, PAPER)],
              "Field Printed - Concept 3 Nozzle Pin - wordmark", bg=BLACK)
    write_svg("concept-3-nozzle_one-colour.svg", W, H,
              [(union(noz, bead), BLACK), (word, BLACK)],
              "Field Printed - Concept 3 Nozzle Pin - one colour")


if __name__ == "__main__":
    c1_files()
    c2_files()
    c3_files()
    print("\n".join(sorted(os.listdir(OUT))))
