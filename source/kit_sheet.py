"""Brand kit sheet: one self-contained HTML page with fonts embedded.

Usage: python3 -I kit_sheet.py <kit_dir> <out_html>
"""
import base64
import os
import sys

KIT, OUT = sys.argv[1], sys.argv[2]


def b64(rel):
    with open(os.path.join(KIT, rel), "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def svg(rel, cls=""):
    with open(os.path.join(KIT, rel)) as fh:
        s = fh.read().strip()
    head, rest = s.split(">", 1)
    head = " ".join(p for p in head.split(" ") if not p.startswith(("width=", "height=")))
    if cls:
        head += f' class="{cls}"'
    return head + ">" + rest


FONTS = f"""
@font-face{{font-family:'FP Stencil';src:url(data:font/ttf;base64,{b64('fonts/BigShouldersStencilDisplay[wght].ttf')}) format('truetype');font-weight:100 900}}
@font-face{{font-family:'FP Mono';src:url(data:font/ttf;base64,{b64('fonts/IBMPlexMono-Bold.ttf')}) format('truetype');font-weight:700}}
@font-face{{font-family:'FP Mono';src:url(data:font/ttf;base64,{b64('fonts/IBMPlexMono-Medium.ttf')}) format('truetype');font-weight:500}}
"""

CSS = """
:root{--black:#1C1F1D;--paper:#EEE9DD;--olive:#5A6332;--coyote:#B39B70;--yellow:#F4C21B;--red:#C8432B;--line:#363b37;--muted:#a3a092}
*{box-sizing:border-box}
body{margin:0;background:var(--black);color:var(--paper);font:500 15px/1.6 'FP Mono',monospace}
.wrap{max-width:1120px;margin:0 auto;padding:40px 16px 80px}
h1,h2{font-family:'FP Stencil',Impact,sans-serif;font-weight:900;text-transform:uppercase;letter-spacing:.07em;margin:0;line-height:.95}
h1{font-size:clamp(48px,9vw,96px)}
h2{font-size:40px;margin-bottom:6px}
.k{font:700 12px/1 'FP Mono',monospace;color:var(--coyote);letter-spacing:.08em;text-transform:uppercase;display:block;margin:0 0 10px}
.lead{color:var(--muted);max-width:720px;margin:14px 0 0}
section{border-top:1px solid var(--line);margin-top:48px;padding-top:32px}
.intro{color:var(--muted);max-width:760px;margin:0 0 24px}
.g{display:grid;gap:20px}
.g2{grid-template-columns:2fr 1fr}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}.g6{grid-template-columns:repeat(6,1fr)}
@media(max-width:760px){.g2,.g3,.g4{grid-template-columns:1fr 1fr}.g6{grid-template-columns:1fr 1fr 1fr}}
.p{background:#151816;border:1px solid var(--line);padding:20px;display:flex;align-items:center;justify-content:center}
.p.flush{padding:0;border:none;background:none}
.p svg,.p img{width:100%;height:auto;display:block}
.p.white{background:#fff}.p.olive{background:var(--olive)}.p.coyote{background:var(--coyote)}
.cap{font-size:12px;color:var(--muted);margin-top:8px;line-height:1.4}
.paper path{fill:var(--paper)}
.yt{background:#fff;padding:14px;display:flex;gap:14px;align-items:flex-end;width:max-content}
.yt span{display:block;border-radius:50%;overflow:hidden;line-height:0}
.yt svg{width:100%;height:100%}
.spec1{font:900 clamp(44px,7.5vw,88px)/.92 'FP Stencil',sans-serif;letter-spacing:.07em;text-transform:uppercase;margin:0}
.spec2{font:700 clamp(18px,3vw,30px)/1.2 'FP Mono',monospace;margin:0}
.rules{margin:0;padding-left:18px}.rules li{margin-bottom:8px}
.sw{border:1px solid var(--line)}
.sw div{height:96px}
.sw p{margin:0;padding:10px 12px;font-size:12px;line-height:1.45}
.sw b{display:block;font-size:13px;color:var(--paper)}
.icons .p{aspect-ratio:1}
.small{display:flex;gap:16px;align-items:center;margin-top:16px;flex-wrap:wrap}
.small span{width:32px;height:32px;display:block}.small span svg{width:100%;height:100%}
.files{font-size:13px;line-height:1.8;color:var(--muted);white-space:pre-wrap;margin:0}
.files b{color:var(--paper)}
"""

icon_rel = "logo/field-printed_icon.svg"
avatars = "".join(f'<span style="width:{s}px;height:{s}px">{svg(icon_rel)}</span>' for s in (98, 48, 24))
formats = [
    ("format_tat-or-not", "Tat or Not"), ("format_field-kit", "Field Kit"),
    ("format_fix-it", "Fix It"), ("format_under-two-hours", "Under Two Hours"),
]
format_tiles = "".join(
    f'<div><div class="p">{svg(f"icons/{k}.svg")}</div><div class="cap">{n}</div></div>' for k, n in formats
)
format_small = "".join(f'<span>{svg(f"icons/{k}_paper.svg")}</span>' for k, _ in formats)
swatches = [
    ("Field Black", "#1C1F1D", "Backgrounds, bench, thumbnail base"),
    ("Paper", "#EEE9DD", "Text and icon ink on dark"),
    ("Olive", "#5A6332", "Panels, lower thirds"),
    ("Coyote", "#B39B70", "Taglines, secondary panels, props"),
    ("Tag Yellow", "#F4C21B", "The logo tag, the Spec Tag, the nozzle. One per frame"),
    ("Fail Red", "#C8432B", "BIN stamp only"),
]
swatch_html = "".join(
    f'<div class="sw"><div style="background:{h}"></div><p><b>{n}</b>{h}<br>{r}</p></div>' for n, h, r in swatches
)

FILES = """<b>logo/</b>        field-printed_logo.svg (main) · _logo-stacked.svg · _icon.svg (avatar)
              one-colour: _paper.svg (for dark) · _black.svg (for light)
<b>banner/</b>      field-printed_banner.svg · _safe-area-guide.svg
<b>art/</b>         field-printed_nozzle.svg · _black.svg (end screens, merch)
<b>icons/</b>       format_tat-or-not · _field-kit · _fix-it · _under-two-hours (full colour, _paper, _black)
<b>stamps/</b>      stamp_passed.svg · stamp_bin.svg
<b>templates/</b>   thumbnail_template.svg · spec-tag_editable.svg (live text: install the fonts first)
<b>youtube/</b>     profile-picture_800x800.png · banner_2560x1440.png · watermark_150x150.png
              thumbnail-template-sample_1280x720.png
<b>fonts/</b>       Big Shoulders Stencil Display · IBM Plex Mono (both free, Open Font License)"""

html = f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Field Printed brand kit</title>
<style>{FONTS}{CSS}</style></head>
<body><div class="wrap">
<span class="k">Brand kit · 31 Oct 2026</span>
<h1>Field Printed</h1>
<p class="lead">One display face, one mono, one way of drawing. The tag is the logo; the nozzle is banner artwork. Everything else is built from the same chamfers, holes and flat colour.</p>

<section>
  <span class="k">01 · Logo</span><h2>The tag</h2>
  <p class="intro">The main logo, used anywhere the channel needs a mark: avatar, watermark, shop and MakerWorld profiles, printed tags, end cards.</p>
  <div class="g g2">
    <div><div class="p flush">{svg('logo/field-printed_logo.svg')}</div><div class="cap">Main logo · field-printed_logo.svg</div></div>
    <div><div class="p flush">{svg('logo/field-printed_logo-stacked.svg')}</div><div class="cap">Stacked, for square spaces</div></div>
  </div>
  <div class="g g3" style="margin-top:20px">
    <div><div class="p white">{svg('logo/field-printed_logo_black.svg')}</div><div class="cap">One colour on light</div></div>
    <div><div class="p olive">{svg('logo/field-printed_logo_paper.svg')}</div><div class="cap">One colour on Olive</div></div>
    <div><div class="yt">{avatars}</div><div class="cap">Avatar at 98, 48, 24 px</div></div>
  </div>
  <p class="cap" style="margin-top:16px">Clear space: keep one eyelet's width of empty space round the logo. Minimum size: 48 px wide for the tag on screen; 50 mm when printed. Never recolour outside the palette, stretch, outline or add shadows.</p>
</section>

<section>
  <span class="k">02 · Banner artwork</span><h2>The nozzle</h2>
  <p class="intro">The nozzle prints the line under the name. Use it on the channel banner, end screens and merch, never as the avatar or in place of the tag. The dashed box marks the area every device shows; nothing important goes outside it.</p>
  <div class="p flush" style="border:1px solid var(--line)">{svg('banner/field-printed_banner_safe-area-guide.svg')}</div>
  <div class="cap">field-printed_banner.svg · upload youtube/banner_2560x1440.png</div>
</section>

<section>
  <span class="k">03 · Type</span><h2>Two faces, nothing else</h2>
  <div class="g g2" style="margin-top:20px">
    <div>
      <p class="spec1">Field Printed<br>Tat or not?</p>
      <p class="cap">Big Shoulders Stencil Display, Black · UPPERCASE, letter-spacing +7%<br>The name, headlines, thumbnail words, stamps</p>
      <p class="spec2" style="margin-top:28px">1h42 · 38 g · held 6.4 kg · PASSED</p>
      <p class="cap">IBM Plex Mono, Bold (Medium for small text)<br>Every number, the Spec Tag, taglines, labels, lower thirds</p>
    </div>
    <div>
      <ul class="rules">
        <li>Stencil for words that need to be seen; mono for words that need to be read.</li>
        <li>Every number is mono, always with its unit: 1h42, 38 g, 42 mm, 6.4 kg.</li>
        <li>Four words at most on a thumbnail.</li>
        <li>No third typeface, no italics, no outlines.</li>
        <li>Descriptions and listings use the platform's own font.</li>
      </ul>
    </div>
  </div>
</section>

<section>
  <span class="k">04 · Colour</span><h2>Palette</h2>
  <div class="g g6" style="margin-top:20px">{swatch_html}</div>
</section>

<section>
  <span class="k">05 · Iconography</span><h2>One way of drawing</h2>
  <div class="g g2" style="margin-top:20px">
    <ul class="rules">
      <li>Flat fills only. No strokes, gradients or shadows.</li>
      <li>Straight edges and 45° chamfers. No rounded corners.</li>
      <li>Holes are circles or straight slots, knocked out.</li>
      <li>Paper is the ink. One Tag Yellow detail per icon.</li>
      <li>Keep detail chunky: if it vanishes at 24 px, cut it. That also means it prints.</li>
    </ul>
    <div><div class="p">{svg('art/field-printed_nozzle.svg')}</div><div class="cap">Nozzle artwork, same rules</div></div>
  </div>
  <div class="g g4 icons" style="margin-top:20px">{format_tiles}</div>
  <div class="small">{format_small}<span class="cap" style="width:auto;height:auto;margin:0">One-colour versions at 32 px, for thumbnails</span></div>
</section>

<section>
  <span class="k">06 · Verdicts</span><h2>Stamps and the Spec Tag</h2>
  <p class="intro">Every verdict uses the logo's tag shape. PASSED is yellow, BIN is the only use of red. The Spec Tag sits bottom-left on every thumbnail and Short.</p>
  <div class="g g3">
    <div><div class="p">{svg('stamps/stamp_passed.svg')}</div><div class="cap">stamp_passed.svg</div></div>
    <div><div class="p">{svg('stamps/stamp_bin.svg')}</div><div class="cap">stamp_bin.svg</div></div>
    <div><div class="p">{svg('templates/spec-tag_sample.svg')}</div><div class="cap">spec-tag_editable.svg (edit the text)</div></div>
  </div>
</section>

<section>
  <span class="k">07 · Thumbnails</span><h2>Template</h2>
  <div class="g g2" style="margin-top:20px">
    <div><div class="p flush"><img src="data:image/png;base64,{b64('youtube/thumbnail-template-sample_1280x720.png')}" alt="Thumbnail template sample"></div><div class="cap">templates/thumbnail_template.svg</div></div>
    <ul class="rules">
      <li>One hero print, on Field Black or in use.</li>
      <li>Four words at most, Paper on dark.</li>
      <li>Format icon top-left, Spec Tag bottom-left.</li>
      <li>One yellow element: the Spec Tag carries the verdict.</li>
      <li>Keep bottom-right clear: YouTube puts the video length there.</li>
    </ul>
  </div>
</section>

<section>
  <span class="k">08 · Files</span>
  <pre class="files">{FILES}</pre>
</section>
</div></body></html>
"""

with open(OUT, "w") as fh:
    fh.write(html)
print(OUT, round(len(html) / 1024), "KB")
