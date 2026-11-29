"""Field Printed brand kit: one display face, one icon language.

Usage: python3 -I brandkit.py <font_dir> <out_dir>

System rules
- Type: Big Shoulders Stencil Display Black for the name, headlines and stamps;
  IBM Plex Mono Bold for numbers, tags and labels. Nothing else.
- Icons: flat fills, straight edges, 45-degree chamfers, circular holes and
  straight slots as knock-outs. No strokes, no rounded corners, no gradients.
- Colour: Paper is the main ink on Field Black; one Tag Yellow element per icon.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], FONT_DIR, os.path.join(OUT, "_tmp")]
sys.path.insert(0, HERE)
import build as B  # noqa: E402
from build import (  # noqa: E402
    poly, rect, circle, union, diff, move, xform, scale_about, bounds, d_of, num,
    fit_icon, op, PathOp, STENCIL, MONO, BLACK, PAPER, COYOTE, YELLOW,
)

RED = "#C8432B"
GRID = "#252926"
PLACEHOLDER = "#2A2E2B"


# ---------------------------------------------------------------- writing
def save(rel, w, h, layers, title, bg=None, extra=""):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(w)} {num(h)}" width="{num(w)}" height="{num(h)}">',
        f"  <title>{title}</title>",
    ]
    if bg:
        out.append(f'  <rect width="{num(w)}" height="{num(h)}" fill="{bg}"/>')
    for p, fill in layers:
        out.append(f'  <path fill="{fill}" d="{d_of(p)}"/>')
    if extra:
        out.append(extra)
    out.append("</svg>")
    with open(path, "w") as fh:
        fh.write("\n".join(out) + "\n")


def save_icon_set(stem, parts, colours, title, radius=200):
    """Full colour, one-colour Paper and one-colour black versions of an icon."""
    fitted = fit_icon(parts, radius=radius)
    save(f"icons/{stem}.svg", 512, 512, list(zip(fitted, colours)), f"Field Printed - {title}")
    whole = union(*fitted)
    save(f"icons/{stem}_paper.svg", 512, 512, [(whole, PAPER)], f"Field Printed - {title} - one colour")
    save(f"icons/{stem}_black.svg", 512, 512, [(whole, BLACK)], f"Field Printed - {title} - one colour")
    return fitted


# ---------------------------------------------------------------- shared shapes
def chamfer_rect(x, y, w, h, c):
    return poly([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
                 (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)])


def rotate(p, deg, cx=256, cy=256):
    t = math.radians(deg)
    a, b = math.cos(t), math.sin(t)
    return xform(p, a, b, -b, a, cx - a * cx + b * cy, cy - b * cx - a * cy)


def tag_shape(x0, y0, h, w):
    """The brand tag: chamfered left end + eyelet, proportions taken from the logo."""
    c = 0.266 * h
    body = poly([(x0 + c, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + c, y0 + h),
                 (x0, y0 + h - c), (x0, y0 + c)])
    eyelet = circle(x0 + 0.234 * h, y0 + h / 2, 0.09 * h)
    return body, eyelet


def text_area(x0, h, w):
    return x0 + 0.447 * h, x0 + w - 0.138 * h


def tag_width_for(text_w, h):
    return 0.447 * h + text_w + 0.2 * h


def place_in_tag(txt, x0, y0, h, w, cap):
    b = bounds(txt)
    l, r = text_area(x0, h, w)
    return move(txt, (l + r) / 2 - (b[0] + b[2]) / 2, y0 + h / 2 + cap / 2)


# ---------------------------------------------------------------- 1. logo
def logo():
    tag, eyelet, fp = B.c1_parts()
    mark = diff(tag, eyelet, fp)

    # icon / avatar
    (icon,) = fit_icon([mark])
    save("logo/field-printed_icon.svg", 512, 512, [(icon, YELLOW)], "Field Printed - icon", bg=BLACK)
    save("logo/field-printed_icon_paper.svg", 512, 512, [(icon, PAPER)], "Field Printed - icon, one colour")
    save("logo/field-printed_icon_black.svg", 512, 512, [(icon, BLACK)], "Field Printed - icon, one colour")

    # horizontal lockup
    cap = 100
    word, _ = STENCIL.text("FIELD PRINTED", cap, 0, 0, tracking=0.07)
    mb = bounds(mark)
    s = (cap * 1.62) / (mb[3] - mb[1])
    m = scale_about(move(mark, -mb[0], -mb[1]), s)
    ib = bounds(m)
    pad, gap = 72, 40
    ih = ib[3] - ib[1]
    H = ih + pad * 2
    m = move(m, pad, pad)
    wb = bounds(word)
    word = move(word, pad + (ib[2] - ib[0]) + gap - wb[0], pad + ih / 2 + cap / 2)
    W = bounds(word)[2] + pad
    save("logo/field-printed_logo.svg", W, H, [(m, YELLOW), (word, PAPER)], "Field Printed - logo", bg=BLACK)
    save("logo/field-printed_logo_paper.svg", W, H, [(m, PAPER), (word, PAPER)], "Field Printed - logo, one colour")
    save("logo/field-printed_logo_black.svg", W, H, [(m, BLACK), (word, BLACK)], "Field Printed - logo, one colour")

    # stacked lockup
    f_word, _ = STENCIL.text("FIELD", cap, 0, 0, tracking=0.07)
    p_word, _ = STENCIL.text("PRINTED", cap, 0, 0, tracking=0.07)
    pw = bounds(p_word)[2] - bounds(p_word)[0]
    s2 = pw * 0.78 / (mb[2] - mb[0])
    m2 = scale_about(move(mark, -mb[0], -mb[1]), s2)
    m2b = bounds(m2)
    Ws = pw + pad * 2
    cx = Ws / 2
    y = pad
    m2 = move(m2, cx - (m2b[2] - m2b[0]) / 2, y)
    y += (m2b[3] - m2b[1]) + cap * 0.55 + cap
    fb = bounds(f_word)
    f_word = move(f_word, cx - (fb[0] + fb[2]) / 2, y)
    y += cap * 0.32 + cap
    pb = bounds(p_word)
    p_word = move(p_word, cx - (pb[0] + pb[2]) / 2, y)
    Hs = y + pad
    words = union(f_word, p_word)
    save("logo/field-printed_logo-stacked.svg", Ws, Hs, [(m2, YELLOW), (words, PAPER)],
         "Field Printed - stacked logo", bg=BLACK)
    save("logo/field-printed_logo-stacked_black.svg", Ws, Hs, [(m2, BLACK), (words, BLACK)],
         "Field Printed - stacked logo, one colour")
    return icon


# ---------------------------------------------------------------- 2. nozzle art + banner
def nozzle():
    """The nozzle redrawn in the tag's language: chamfers at the tag's ratio, round hole."""
    shank = rect(220, 98, 72, 58)
    notches = []
    for ny in (114, 136):
        notches += [poly([(214, ny - 9), (230, ny), (214, ny + 9)]),
                    poly([(298, ny - 9), (282, ny), (298, ny + 9)])]
    shank = diff(shank, *notches)
    bx, by, bw, bh = 150, 156, 212, 108
    body = chamfer_rect(bx, by, bw, bh, 0.266 * bh)
    cone = poly([(180, by + bh - 1), (332, by + bh - 1), (264, 372), (248, 372)])
    hole = circle(256, by + bh / 2, 30)
    return diff(union(shank, body, cone), hole), (256, 372)


def nozzle_art():
    noz, (tx, ty) = nozzle()
    bead = rect(118, ty + 20, tx + 8 - 118, 18)
    fitted = fit_icon([noz, bead], radius=214)
    save("art/field-printed_nozzle.svg", 512, 512, list(zip(fitted, (YELLOW, PAPER))),
         "Field Printed - nozzle artwork", bg=BLACK)
    save("art/field-printed_nozzle_black.svg", 512, 512, [(union(*fitted), BLACK)],
         "Field Printed - nozzle artwork, one colour")


def banner():
    W, H = 2560, 1440
    sa_w, sa_h = 1546, 423
    # faint build-plate / map grid
    lines = [rect(x, 0, 2, H) for x in range(0, W + 1, 80)] + [rect(0, y, W, 2) for y in range(0, H + 1, 80)]
    grid = union(*lines)

    cap = 148
    word, _ = STENCIL.text("FIELD PRINTED", cap, 0, 0, tracking=0.07)
    noz, (tx, ty) = nozzle()
    nb = bounds(noz)
    s = (cap * 1.8) / (nb[3] - nb[1])
    noz = scale_about(move(noz, -tx, -ty), s)  # tip at (0, 0)
    nzb = bounds(noz)
    nz_h, nz_w = nzb[3] - nzb[1], nzb[2] - nzb[0]
    gap_tip, bead_h = 20 * s, 20 * s
    tag_cap, tag_gap = 42, 34
    tagline, _ = MONO.text("USEFUL PRINTS. NO TAT.", tag_cap, 0, 0, tracking=0.08)

    wb = bounds(word)
    word_w = wb[2] - wb[0]
    gap = cap * 0.42
    total_w = word_w + gap + nz_w
    x_start = W / 2 - total_w / 2
    block_h = nz_h + gap_tip + bead_h + tag_gap + tag_cap
    top = H / 2 - block_h / 2
    tip_y = top + nz_h
    bead_y = tip_y + gap_tip
    word = move(word, x_start - wb[0], bead_y - cap * 0.36)
    tip_x = x_start + word_w + gap - nzb[0]
    noz = move(noz, tip_x, tip_y)
    bead = rect(0, bead_y, tip_x + 8 * s, bead_h)
    tb = bounds(tagline)
    tagline = move(tagline, x_start - tb[0], bead_y + bead_h + tag_gap + tag_cap)

    content = union(word, noz, tagline)
    cb = bounds(content)
    sa = ((W - sa_w) / 2, (H - sa_h) / 2, (W + sa_w) / 2, (H + sa_h) / 2)
    inside = cb[0] >= sa[0] and cb[1] >= sa[1] and cb[2] <= sa[2] and cb[3] <= sa[3]
    print(f"banner content {[round(v) for v in cb]} inside safe area {[round(v) for v in sa]}: {inside}")

    layers = [(grid, GRID), (bead, PAPER), (word, PAPER), (noz, YELLOW), (tagline, COYOTE)]
    save("banner/field-printed_banner.svg", W, H, layers, "Field Printed - YouTube banner", bg=BLACK)
    guide = (f'  <rect x="{num(sa[0])}" y="{num(sa[1])}" width="{sa_w}" height="{sa_h}" fill="none" '
             f'stroke="{RED}" stroke-width="4" stroke-dasharray="16 12"/>')
    save("banner/field-printed_banner_safe-area-guide.svg", W, H, layers,
         "Field Printed - banner with phone-safe area marked", bg=BLACK, extra=guide)


# ---------------------------------------------------------------- 3. format icons
def icon_tat_or_not():
    h, w = 188, 304
    x0, y0 = 256 - w / 2, 256 - h / 2
    body, eyelet = tag_shape(x0, y0, h, w)
    q, _ = STENCIL.text("?", 120, 0, 0)
    q = place_in_tag(q, x0, y0, h, w, 120)
    return save_icon_set("format_tat-or-not", [diff(body, eyelet, q), eyelet],
                         [PAPER, YELLOW], "Tat or Not")


def icon_field_kit():
    flap = chamfer_rect(128, 112, 256, 100, 0)
    flap = poly([(128, 112), (384, 112), (384, 184), (356, 212), (156, 212), (128, 184)])
    snap = circle(256, 166, 20)
    body = poly([(140, 226), (372, 226), (372, 380), (332, 420), (180, 420), (140, 380)])
    straps = [rect(164, 270, 184, 18), rect(164, 324, 184, 18)]
    body = diff(body, *straps)
    return save_icon_set("format_field-kit", [diff(flap, snap), body, snap],
                         [PAPER, PAPER, YELLOW], "Field Kit")


def icon_fix_it():
    handle = rect(150, 232, 170, 48)
    head = chamfer_rect(296, 181, 150, 150, 40)
    jaw = rect(386, 228, 70, 56)
    tail = chamfer_rect(66, 196, 120, 120, 32)
    tail_hole = circle(126, 256, 26)
    spanner = diff(union(handle, head, tail), jaw, tail_hole)
    r = 56 / math.sqrt(3)
    hx, hy = 404, 256
    nut = poly([(hx - r, hy), (hx - r / 2, hy - 28), (hx + r / 2, hy - 28), (hx + r, hy),
                (hx + r / 2, hy + 28), (hx - r / 2, hy + 28)])
    nut = diff(nut, circle(hx, hy, 10))
    spanner = diff(spanner, rect(hx - r - 4, 228, 2 * r + 8, 56))  # clear gap round the nut
    nut = scale_about(move(nut, -hx, -hy), 0.86, hx, hy)
    parts = [rotate(spanner, -45), rotate(nut, -45)]
    return save_icon_set("format_fix-it", parts, [PAPER, YELLOW], "Fix It")


def icon_under_two_hours():
    cx, cy, size = 256, 286, 290
    outer = chamfer_rect(cx - size / 2, cy - size / 2, size, size, 0.293 * size)
    ring_w = 30
    inner = chamfer_rect(cx - size / 2 + ring_w, cy - size / 2 + ring_w, size - 2 * ring_w,
                         size - 2 * ring_w, 0.293 * (size - 2 * ring_w))
    stem = rect(242, cy - size / 2 - 24, 28, 28)
    crown = rect(214, cy - size / 2 - 58, 84, 36)
    case = union(diff(outer, inner), stem, crown)
    two_h, _ = STENCIL.text("2H", 104, 0, 0, tracking=0.04)
    b = bounds(two_h)
    two_h = move(two_h, cx - (b[0] + b[2]) / 2, cy + 52)
    return save_icon_set("format_under-two-hours", [case, two_h], [PAPER, YELLOW], "Under Two Hours")


# ---------------------------------------------------------------- 4. stamps, spec tag, thumbnail
def stamp(word, fill, ink, stem):
    h, cap = 188, 96
    txt, _ = STENCIL.text(word, cap, 0, 0, tracking=0.07)
    tw = bounds(txt)[2] - bounds(txt)[0]
    w = tag_width_for(tw, h)
    pad = 24
    body, eyelet = tag_shape(pad, pad, h, w)
    txt = place_in_tag(txt, pad, pad, h, w, cap)
    save(f"stamps/{stem}.svg", w + pad * 2, h + pad * 2,
         [(diff(body, eyelet, txt), fill), (txt, ink)], f"Field Printed - {word} stamp")


def mono_font_size(cap):
    return cap * MONO.upem / MONO.cap


def stencil_font_size(cap):
    return cap * STENCIL.upem / STENCIL.cap


def spec_tag_template():
    """Spec Tag with live, editable text (needs IBM Plex Mono installed)."""
    h, cap = 96, 34
    sample = "1h42 · 38 g · held 6.4 kg · PASSED"
    txt, _ = MONO.text(sample, cap, 0, 0)
    tw = bounds(txt)[2] - bounds(txt)[0]
    w = tag_width_for(tw, h)
    pad = 12
    body, eyelet = tag_shape(pad, pad, h, w)
    l, _ = text_area(pad, h, w)
    fs = mono_font_size(cap)
    live = (f'  <text x="{num(l)}" y="{num(pad + h / 2 + cap / 2)}" font-family="IBM Plex Mono, monospace" '
            f'font-weight="700" font-size="{num(fs)}" fill="{BLACK}">{sample.replace("£", "&#163;")}</text>')
    save("templates/spec-tag_editable.svg", w + pad * 2, h + pad * 2, [(diff(body, eyelet), YELLOW)],
         "Field Printed - Spec Tag (edit the text)", extra=live)
    # outlined sample for previews
    txt = move(txt, l - bounds(txt)[0], pad + h / 2 + cap / 2)
    save("templates/spec-tag_sample.svg", w + pad * 2, h + pad * 2,
         [(diff(body, eyelet), YELLOW), (txt, BLACK)], "Field Printed - Spec Tag sample")
    return w + pad * 2, h + pad * 2


def thumbnail_template(fmt_icon_paper):
    """1280x720 thumbnail: one hero object, <=4 words, Spec Tag, format icon. One yellow element."""
    W, H = 1280, 720
    m = 56
    photo = rect(480, 0, W - 480, H)
    # format icon, top left
    ib = bounds(union(*fmt_icon_paper))
    s = 84 / (ib[3] - ib[1])
    icon = scale_about(move(union(*fmt_icon_paper), -ib[0], -ib[1]), s, m, m)
    # spec tag, bottom left
    h, cap = 84, 30
    sample = "1h42 · 38 g · held 6.4 kg · PASSED"
    txt, _ = MONO.text(sample, cap, 0, 0)
    tw = bounds(txt)[2] - bounds(txt)[0]
    w = tag_width_for(tw, h)
    x0, y0 = m, H - m - h
    body, eyelet = tag_shape(x0, y0, h, w)
    l, _ = text_area(x0, h, w)
    head_cap = 150
    hfs = stencil_font_size(head_cap)
    live = "\n".join([
        f'  <text x="{W - 480 + 80}" y="{H / 2 + 8}" font-family="IBM Plex Mono, monospace" font-weight="700" '
        f'font-size="22" fill="#6b6f6a" text-anchor="middle">HERO PRINT PHOTO</text>',
        f'  <text x="{W - 480 + 80}" y="{H / 2 + 40}" font-family="IBM Plex Mono, monospace" font-weight="500" '
        f'font-size="18" fill="#6b6f6a" text-anchor="middle">one object, on Field Black or in use</text>',
        f'  <text x="{m - 4}" y="{m + 84 + 40 + head_cap}" font-family="Big Shoulders Stencil Display, sans-serif" '
        f'font-weight="900" font-size="{num(hfs)}" letter-spacing="{num(hfs * 0.03)}" fill="{PAPER}">TAT OR</text>',
        f'  <text x="{m - 4}" y="{m + 84 + 40 + head_cap * 2 + 30}" font-family="Big Shoulders Stencil Display, sans-serif" '
        f'font-weight="900" font-size="{num(hfs)}" letter-spacing="{num(hfs * 0.03)}" fill="{PAPER}">NOT?</text>',
        f'  <text x="{num(l)}" y="{num(y0 + h / 2 + cap / 2)}" font-family="IBM Plex Mono, monospace" font-weight="700" '
        f'font-size="{num(mono_font_size(cap))}" fill="{BLACK}">{sample.replace("£", "&#163;")}</text>',
    ])
    # the placeholder text sits centred in the photo area
    live = live.replace(f'x="{W - 480 + 80}"', f'x="{480 + (W - 480) / 2}"')
    save("templates/thumbnail_template.svg", W, H,
         [(photo, PLACEHOLDER), (icon, PAPER), (diff(body, eyelet), YELLOW)],
         "Field Printed - thumbnail template (swap the photo, edit the text)", bg=BLACK, extra=live)


if __name__ == "__main__":
    logo()
    nozzle_art()
    banner()
    tat = icon_tat_or_not()
    icon_field_kit()
    icon_fix_it()
    icon_under_two_hours()
    stamp("PASSED", YELLOW, BLACK, "stamp_passed")
    stamp("BIN", RED, PAPER, "stamp_bin")
    spec_tag_template()
    thumbnail_template(tat)
    for root, _, files in sorted(os.walk(OUT)):
        if "_tmp" in root:
            continue
        for f in sorted(files):
            print(os.path.relpath(os.path.join(root, f), OUT))
