"""Field Printed motion graphics pack.

Usage:
  python3 -I motion.py <font_dir> <out_dir> frames <name> <t1,t2,...>   # stills for checking
  python3 -I motion.py <font_dir> <out_dir> render                       # all clips
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR, OUT, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
REST = sys.argv[4:]
sys.argv = [sys.argv[0], FONT_DIR, os.path.join(tempfile.gettempdir(), "fp_tmp")]
sys.path.insert(0, HERE)
import brandkit as K  # noqa: E402
import build as B  # noqa: E402
from build import (union, diff, move, scale_about, bounds, d_of, rect, op, PathOp,  # noqa: E402
                   STENCIL, MONO, BLACK, PAPER, COYOTE, YELLOW)

W, H, FPS = 1920, 1080, 30
RED = "#C8432B"
GRID = "#222724"
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------ easing
def clamp(x):
    return max(0.0, min(1.0, x))


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_back(x, s=1.6):
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------------------ shared geometry
def grid_d():
    lines = [rect(x, 0, 1.5, H) for x in range(0, W + 1, 48)] + [rect(0, y, W, 1.5) for y in range(0, H + 1, 48)]
    return d_of(union(*lines))


GRID_D = grid_d()


def lockup(cap):
    """Tag body, FP letters and wordmark in px, origin at the lockup's top-left."""
    tag, eyelet, fp = B.c1_parts()
    body = diff(tag, eyelet)
    letters = op(fp, tag, PathOp.INTERSECTION)
    tb = bounds(body)
    k = cap * 1.62 / (tb[3] - tb[1])
    body = scale_about(move(body, -tb[0], -tb[1]), k)
    letters = scale_about(move(letters, -tb[0], -tb[1]), k)
    word, _ = STENCIL.text("FIELD PRINTED", cap, 0, 0, tracking=0.07)
    bb = bounds(body)
    gap = cap * 0.4
    wb = bounds(word)
    word = move(word, bb[2] + gap - wb[0], (bb[3] - bb[1]) / 2 + cap / 2)
    return body, letters, word


def nozzle_px(height):
    noz, (tx, ty) = K.nozzle()
    nb = bounds(noz)
    s = height / (nb[3] - nb[1])
    return scale_about(move(noz, -tx, -ty), s)  # tip at (0, 0)


def svg(content, bg=True):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    base = (f'<rect width="{W}" height="{H}" fill="{BLACK}"/><path fill="{GRID}" d="{GRID_D}"/>' if bg else "")
    return head + base + content + "</svg>"


def g(d, fill, tf="", opacity=1.0, clip=None):
    a = f' transform="{tf}"' if tf else ""
    o = f' opacity="{opacity:.3f}"' if opacity < 1 else ""
    c = f' clip-path="url(#{clip})"' if clip else ""
    return f'<path fill="{fill}" d="{d}"{a}{o}{c}/>'


# ------------------------------------------------------------ 1. title sting
STING_LEN = 3.2
CAP = 112
s_body, s_letters, s_word = lockup(CAP)
lb = bounds(union(s_body, s_word))
_nz = bounds(nozzle_px(CAP * 1.55))
EXTRA = 40 - _nz[0] + _nz[2]
LX = (W - (lb[2] - lb[0] + EXTRA)) / 2 - lb[0]
LY = H / 2 - 130
S_BODY, S_LET, S_WORD = (d_of(move(p, LX, LY)) for p in (s_body, s_letters, s_word))
sb = bounds(move(s_body, LX, LY))
sl = bounds(move(s_letters, LX, LY))
sw = bounds(move(s_word, LX, LY))
LINE_Y = sw[3] + 40
LINE_H = 16
LINE_X0 = sb[0]
LINE_X1 = sw[2] + 40 - _nz[0]
NOZ = nozzle_px(CAP * 1.55)
NOZ_D = d_of(NOZ)
NOZ_W = bounds(NOZ)
TAGLINE, _ = MONO.text("USEFUL PRINTS. NO TAT.", 30, 0, 0, tracking=0.1)
tlb = bounds(TAGLINE)
TAGLINE = move(TAGLINE, sw[0] - tlb[0], LINE_Y + LINE_H + 44 + 30)
TAG_D = d_of(TAGLINE)
TL = bounds(TAGLINE)


def sting(t):
    parts = []
    # tag drops in
    p = ease_back(seg(t, 0.0, 0.45), 1.2)
    dy = (1 - p) * -760
    parts.append(g(S_BODY, YELLOW, f"translate(0 {dy:.1f})"))
    # FP stamps on
    q = seg(t, 0.42, 0.68)
    if q > 0:
        sc = 1.35 - 0.35 * ease_out(q)
        cx, cy = (sl[0] + sl[2]) / 2, (sl[1] + sl[3]) / 2
        tf = f"translate({cx:.1f} {cy:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})"
        parts.append(g(S_LET, BLACK, tf, opacity=min(1, q * 2.5)))
    # nozzle prints the line, revealing the word
    m = ease_in_out(seg(t, 0.65, 1.75))
    x = LINE_X0 + (LINE_X1 - LINE_X0) * m
    defs = (f'<defs><clipPath id="reveal"><rect x="0" y="0" width="{x:.1f}" height="{H}"/></clipPath>'
            f'<clipPath id="type"><rect x="0" y="0" width="{TL[0] + (TL[2] - TL[0]) * seg(t, 1.85, 2.35):.1f}" height="{H}"/></clipPath></defs>')
    parts.insert(0, defs)
    if t >= 0.65:
        parts.append(g(S_WORD, PAPER, clip="reveal"))
        parts.append(f'<rect x="{LINE_X0:.1f}" y="{LINE_Y:.1f}" width="{max(0, x - LINE_X0):.1f}" height="{LINE_H}" fill="{PAPER}"/>')
        appear = seg(t, 0.55, 0.7)
        lift = (1 - ease_out(appear)) * -60
        parts.append(g(NOZ_D, YELLOW, f"translate({x:.1f} {LINE_Y - 14 + lift:.1f})", opacity=appear))
    if t >= 1.85:
        parts.append(g(TAG_D, COYOTE, clip="type"))
    body = "".join(parts)
    fade = 1 - seg(t, STING_LEN - 0.3, STING_LEN)
    if fade < 1:
        body = f'<g opacity="{fade:.3f}">{body}</g>'
    return svg(body)


# ------------------------------------------------------------ 2. spec tag lower third
SPEC_LEN = 4.0
SPEC_H = 100
SPEC_CAP = 36


def spec_parts(text):
    txt, _ = MONO.text(text, SPEC_CAP, 0, 0) if text else (None, 0)
    tw = (bounds(txt)[2] - bounds(txt)[0]) if text else 560
    w = K.tag_width_for(tw, SPEC_H)
    x0, y0 = 0, 0
    body, eyelet = K.tag_shape(x0, y0, SPEC_H, w)
    tagd = d_of(diff(body, eyelet))
    td = None
    if text:
        l, _ = K.text_area(x0, SPEC_H, w)
        td = d_of(move(txt, l - bounds(txt)[0], y0 + SPEC_H / 2 + SPEC_CAP / 2))
    return tagd, td, w


def spec(t, tagd, td, w):
    X, Y = 96, H - 96 - SPEC_H
    inn = ease_out(seg(t, 0.0, 0.35))
    out = ease_in_out(seg(t, SPEC_LEN - 0.4, SPEC_LEN))
    x = -w - 40 + (X + w + 40) * inn - (X + w + 40) * out
    parts = [g(tagd, YELLOW, f"translate({x:.1f} {Y})")]
    if td:
        r = seg(t, 0.3, 0.7)
        parts.insert(0, f'<defs><clipPath id="c"><rect x="0" y="0" width="{(w * r):.1f}" height="{SPEC_H}"/></clipPath></defs>')
        parts.append(f'<g transform="translate({x:.1f} {Y})"><path fill="{BLACK}" d="{td}" clip-path="url(#c)"/></g>')
    return svg("".join(parts), bg=False)


# ------------------------------------------------------------ 3. verdict stamps
STAMP_LEN = 2.5


def stamp_parts(word, h=230, cap=118):
    txt, _ = STENCIL.text(word, cap, 0, 0, tracking=0.07)
    tw = bounds(txt)[2] - bounds(txt)[0]
    w = K.tag_width_for(tw, h)
    body, eyelet = K.tag_shape(0, 0, h, w)
    txt = K.place_in_tag(txt, 0, 0, h, w, cap)
    return d_of(diff(body, eyelet, txt)), d_of(txt), w, h


def stamp(t, bodyd, txtd, w, h, fill, ink):
    cx, cy = W * 0.68, H * 0.42
    a = seg(t, 0.0, 0.18)
    b = seg(t, 0.18, 0.3)
    sc = (1.7 - 0.75 * ease_out(a)) if a < 1 else (0.95 + 0.05 * ease_out(b))
    op_ = min(1, a * 3) * (1 - seg(t, STAMP_LEN - 0.4, STAMP_LEN))
    shake = math.sin(t * 90) * 6 * (1 - seg(t, 0.18, 0.42)) * (a >= 1)
    tf = (f"translate({cx + shake:.1f} {cy:.1f}) rotate(-6) scale({sc:.3f}) translate({-w / 2:.1f} {-h / 2:.1f})")
    return svg(f'<g transform="{tf}" opacity="{op_:.3f}"><path fill="{fill}" d="{bodyd}"/><path fill="{ink}" d="{txtd}"/></g>', bg=False)


# ------------------------------------------------------------ 4. end card
END_LEN = 20.0
e_body, e_letters, e_word = lockup(70)
eb = bounds(union(e_body, e_word))
EX, EY = (W - (eb[2] - eb[0])) / 2 - eb[0], 110
E_BODY = d_of(diff(move(e_body, EX, EY), move(e_letters, EX, EY)))
E_WORD = d_of(move(e_word, EX, EY))
BOX_W, BOX_H = 720, 405
BOXES = [((W / 2 - BOX_W - 40), 360, "WATCH NEXT"), ((W / 2 + 40), 360, "MORE TESTS")]


def frame_outline(x, y, w, h, c=28, sw=4):
    outer = K.chamfer_rect(x, y, w, h, c)
    inner = K.chamfer_rect(x + sw, y + sw, w - 2 * sw, h - 2 * sw, c - sw * 0.4)
    return d_of(diff(outer, inner))


END_LABELS = []
for bx, by, label in BOXES:
    lab, _ = MONO.text(label, 22, 0, 0, tracking=0.12)
    lb_ = bounds(lab)
    END_LABELS.append((d_of(move(lab, bx - lb_[0], by - 22)), frame_outline(bx, by + 10, BOX_W, BOX_H)))
END_TAG, _ = MONO.text("USEFUL PRINTS. NO TAT.", 26, 0, 0, tracking=0.1)
etb = bounds(END_TAG)
END_TAG = d_of(move(END_TAG, (W - (etb[2] - etb[0])) / 2 - etb[0], H - 110))


def endcard(t):
    a = ease_out(seg(t, 0.0, 0.6))
    parts = [f'<g opacity="{a:.3f}" transform="translate(0 {(1 - a) * -30:.1f})">'
             f'{g(E_BODY, YELLOW)}{g(E_WORD, PAPER)}</g>']
    for i, (labd, boxd) in enumerate(END_LABELS):
        b = ease_out(seg(t, 0.3 + i * 0.15, 0.9 + i * 0.15))
        parts.append(f'<g opacity="{b:.3f}">{g(labd, COYOTE)}{g(boxd, "#3A403B")}</g>')
    c = seg(t, 0.8, 1.3)
    parts.append(g(END_TAG, COYOTE, opacity=c))
    return svg("".join(parts))


# ------------------------------------------------------------ rendering
def raster(svg_text, path):
    tmp = path + ".svg"
    with open(tmp, "w") as fh:
        fh.write(svg_text)
    subprocess.run(["rsvg-convert", "-o", path, tmp], check=True)
    os.remove(tmp)


def encode(frames_fn, n, name, alpha=False, hold_from=None, total=None):
    work = tempfile.mkdtemp(prefix="fp_")
    last = n if hold_from is None else hold_from
    for i in range(last):
        raster(frames_fn(i / FPS), os.path.join(work, f"f{i:04d}.png"))
    out = os.path.join(OUT, name)
    tmp_out = out + ".part" + os.path.splitext(name)[1]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "f%04d.png")]
    if hold_from is not None:
        hold = total - hold_from / FPS
        cmd += ["-vf", f"tpad=stop_mode=clone:stop_duration={hold:.3f}"]
    if alpha:
        cmd += ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    cmd += ["-r", str(FPS), tmp_out]
    subprocess.run(cmd, check=True)
    os.replace(tmp_out, out)
    shutil.rmtree(work)
    print("wrote", name)


SPEC_SAMPLE = spec_parts("1h42 · 38 g · held 6.4 kg · PASSED")
SPEC_BLANK = spec_parts("")
PASSED = stamp_parts("PASSED")
BIN = stamp_parts("BIN")

CLIPS = {
    "sting": (sting, STING_LEN),
    "spec": (lambda t: spec(t, *SPEC_SAMPLE), SPEC_LEN),
    "spec-blank": (lambda t: spec(t, *SPEC_BLANK), SPEC_LEN),
    "passed": (lambda t: stamp(t, PASSED[0], PASSED[1], PASSED[2], PASSED[3], YELLOW, BLACK), STAMP_LEN),
    "bin": (lambda t: stamp(t, BIN[0], BIN[1], BIN[2], BIN[3], RED, PAPER), STAMP_LEN),
    "end": (endcard, END_LEN),
}

if MODE == "frames":
    name, times = REST[0], [float(x) for x in REST[1].split(",")]
    fn = CLIPS[name][0]
    for t in times:
        p = os.path.join(OUT, f"{name}_{t:.2f}.png")
        raster(fn(t), p)
        print(p)
elif MODE == "spec-only":
    encode(CLIPS["spec"][0], int(SPEC_LEN * FPS), "02_spec-tag_sample.mov", alpha=True)
elif MODE == "render":
    encode(sting, int(STING_LEN * FPS), "01_title-sting.mp4")
    encode(CLIPS["spec"][0], int(SPEC_LEN * FPS), "02_spec-tag_sample.mov", alpha=True)
    encode(CLIPS["spec-blank"][0], int(SPEC_LEN * FPS), "03_spec-tag_blank.mov", alpha=True)
    encode(CLIPS["passed"][0], int(STAMP_LEN * FPS), "04_stamp_passed.mov", alpha=True)
    encode(CLIPS["bin"][0], int(STAMP_LEN * FPS), "05_stamp_bin.mov", alpha=True)
    encode(endcard, int(END_LEN * FPS), "06_end-card_20s.mp4", hold_from=int(1.4 * FPS), total=END_LEN)
