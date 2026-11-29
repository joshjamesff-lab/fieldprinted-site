"""Build a self-contained comparison sheet from the generated SVGs.

Usage: python3 -I sheet.py <svg_dir> <out_html>
"""
import os
import sys

SRC, OUT = sys.argv[1], sys.argv[2]


def svg(name, cls=""):
    with open(os.path.join(SRC, name)) as fh:
        s = fh.read().strip()
    # drop fixed pixel size so CSS controls it
    head, rest = s.split(">", 1)
    head = " ".join(p for p in head.split(" ") if not p.startswith(("width=", "height=")))
    if cls:
        head += f' class="{cls}"'
    return head + ">" + rest


CONCEPTS = [
    {
        "key": "concept-1-tag",
        "num": "01",
        "name": "Inspection Tag",
        "idea": "Every print gets inspected. The logo is the tag that says it passed.",
        "why": [
            "Locks into the Spec Tag on every thumbnail, so the whole channel looks like one system.",
            "Stencil letters are kit-crate language, and they are cut-through printable: the stencil bridges keep the middle of the P attached, so you can print it as a real tag for every order.",
            "The FP stays readable at 48 px, where most avatars are seen.",
        ],
        "watch": "Tags also mean price tags. The eyelet, stencil and yellow keep it reading as inspection, so never pair it with a price.",
        "best": "Avatar, order tags, thumbnails",
        "font": "Big Shoulders Stencil Display, Black",
    },
    {
        "key": "concept-2-layers",
        "num": "02",
        "name": "Layer Field",
        "idea": "The name, drawn: a landscape built layer by layer on a build plate. The yellow cap is the layer printing now.",
        "why": [
            "The only concept that says both “field” and “printing” without any letters, so it works before people know the name.",
            "Calm and the most premium of the three; it travels best beyond airsoft, to caravans and tabletop.",
            "Every layer is a thick bar, so it embosses cleanly into a print.",
        ],
        "watch": "Landscape marks are common in outdoor brands, and the thin hill tips fade below 24 px, where it becomes a striped mound.",
        "best": "Banner, merch, patches, the broadest audience",
        "font": "Barlow Condensed, ExtraBold",
    },
    {
        "key": "concept-3-nozzle",
        "num": "03",
        "name": "Nozzle Pin",
        "idea": "A brass nozzle that doubles as a map pin, laying the line it was dropped on. In the wordmark it has just printed the line under the name.",
        "why": [
            "The most memorable idea and the strongest silhouette; every printer owner knows the nozzle at a glance.",
            "Best of the three as a single-colour watermark, sticker or patch.",
            "The mono type matches the numbers on your Spec Tag.",
        ],
        "watch": "Nozzles are the most common symbol in printing logos. The pin hole and the printed line make it yours, so never draw it without them. The mono wordmark is the plainest of the three.",
        "best": "Watermark, stickers, patches",
        "font": "IBM Plex Mono, Bold",
    },
]

CSS = """
:root{--black:#1C1F1D;--paper:#EEE9DD;--olive:#5A6332;--coyote:#B39B70;--yellow:#F4C21B;--line:#3a3f3b;--muted:#a9a596}
*{box-sizing:border-box}
body{margin:0;background:var(--black);color:var(--paper);font:16px/1.55 'Barlow',system-ui,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:40px 16px 80px}
h1{font:800 clamp(34px,6vw,56px)/1 'Barlow Condensed',sans-serif;letter-spacing:.02em;text-transform:uppercase;margin:0 0 8px}
h2{font:800 30px/1.1 'Barlow Condensed',sans-serif;text-transform:uppercase;letter-spacing:.03em;margin:0}
h3{font:600 13px/1 'IBM Plex Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--coyote);margin:0 0 10px}
p{margin:0 0 12px}
.lead{color:var(--muted);max-width:760px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
@media(max-width:760px){.grid2{grid-template-columns:1fr}}
.brief{border-top:1px solid var(--line);margin-top:32px;padding-top:28px}
.brief ul{margin:0;padding-left:18px}
.brief li{margin:0 0 6px}
.concept{border-top:1px solid var(--line);margin-top:48px;padding-top:32px}
.tag{font:600 12px/1 'IBM Plex Mono',monospace;color:var(--black);background:var(--yellow);padding:5px 8px;display:inline-block;margin-bottom:12px}
.idea{font-size:19px;max-width:760px;margin:10px 0 24px}
.panel{background:#151816;border:1px solid var(--line);padding:24px;display:flex;align-items:center;justify-content:center}
.panel svg{width:100%;height:auto;display:block}
.panel.light{background:#fff}
.panel.olive{background:var(--olive)}
.panel.coyote{background:var(--coyote)}
.cap{font:500 12px/1.4 'IBM Plex Mono',monospace;color:var(--muted);margin-top:8px}
.row{display:grid;grid-template-columns:2fr 1fr;gap:24px;margin-bottom:24px}
@media(max-width:760px){.row{grid-template-columns:1fr}}
.icon svg{max-width:240px}
.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-bottom:24px}
@media(max-width:760px){.trio{grid-template-columns:1fr}}
.rev path{fill:var(--paper)}
.blk path{fill:var(--black)}
.tests{display:flex;flex-wrap:wrap;gap:28px;align-items:flex-end;margin-bottom:24px}
.panel.full{padding:0;border:none;background:none}
.yt{background:#fff;padding:14px;display:flex;gap:14px;align-items:flex-end}
.av{display:flex;gap:14px;align-items:flex-end}
.av span{display:block;border-radius:50%;overflow:hidden;line-height:0}
.av svg{width:100%;height:100%}
.fav{width:16px;height:16px;line-height:0}
.fav svg{width:16px;height:16px}
.thumb{position:relative;width:320px;max-width:100%;aspect-ratio:16/9;background:linear-gradient(135deg,#3b4229,#1C1F1D 70%);overflow:hidden}
.thumb .t{position:absolute;left:16px;top:14px;font:800 40px/0.95 'Barlow Condensed',sans-serif;text-transform:uppercase}
.thumb .t em{font-style:normal;color:var(--yellow)}
.thumb .spec{position:absolute;left:14px;bottom:14px;font:500 11px/1 'IBM Plex Mono',monospace;background:var(--yellow);color:var(--black);padding:6px 8px}
.thumb .wm{position:absolute;right:10px;bottom:8px;width:40px;height:40px;opacity:.85}
.thumb .wm svg{width:100%;height:100%}
.notes{display:grid;grid-template-columns:3fr 2fr;gap:28px}
@media(max-width:760px){.notes{grid-template-columns:1fr}}
.notes ul{margin:0;padding-left:18px}
.notes li{margin-bottom:8px}
.k{font:600 12px/1 'IBM Plex Mono',monospace;color:var(--coyote);letter-spacing:.06em;text-transform:uppercase;display:block;margin:0 0 6px}
.rec{margin-top:56px;border:2px solid var(--yellow);padding:24px}
.rec h2{color:var(--yellow);margin-bottom:10px}
.files{font:500 13px/1.7 'IBM Plex Mono',monospace;color:var(--muted)}
"""


def concept_block(c):
    k = c["key"]
    word = svg(f"{k}_wordmark.svg")
    icon = svg(f"{k}_icon.svg")
    one = svg(f"{k}_one-colour.svg")
    one_rev = svg(f"{k}_one-colour.svg", "rev")
    one_blk = svg(f"{k}_one-colour.svg", "blk")
    icon_one = svg(f"{k}_icon-one-colour.svg", "rev")
    avatars = "".join(
        f'<span style="width:{s}px;height:{s}px">{icon}</span>' for s in (98, 48, 24)
    )
    why = "".join(f"<li>{w}</li>" for w in c["why"])
    return f"""
<section class="concept">
  <span class="tag">CONCEPT {c['num']}</span>
  <h2>{c['name']}</h2>
  <p class="idea">{c['idea']}</p>
  <div class="row">
    <div><div class="panel full">{word}</div><div class="cap">Wordmark, full colour · {k}_wordmark.svg</div></div>
    <div><div class="panel full icon">{icon}</div><div class="cap">Icon · {k}_icon.svg</div></div>
  </div>
  <div class="trio">
    <div><div class="panel light">{one}</div><div class="cap">One colour · {k}_one-colour.svg</div></div>
    <div><div class="panel olive">{one_rev}</div><div class="cap">Same file, Paper on Olive</div></div>
    <div><div class="panel coyote">{one_blk}</div><div class="cap">Same file, black on Coyote (patch, sticker)</div></div>
  </div>
  <h3>Where it has to work</h3>
  <div class="tests">
    <div><div class="yt"><div class="av">{avatars}</div></div><div class="cap">YouTube avatar at 98, 48, 24 px</div></div>
    <div><div class="yt"><div class="fav">{icon}</div></div><div class="cap">Favicon 16 px</div></div>
    <div><div class="thumb"><div class="t">Tat<br><em>or not?</em></div><div class="spec">1h42 · 38 g · £0.71</div><div class="wm">{icon_one}</div></div><div class="cap">Video watermark, one-colour icon</div></div>
  </div>
  <div class="notes">
    <div><span class="k">Why it works</span><ul>{why}</ul></div>
    <div><span class="k">Watch out</span><p>{c['watch']}</p><span class="k">Best at</span><p>{c['best']}</p><span class="k">Wordmark type</span><p>{c['font']}</p></div>
  </div>
</section>"""


html = f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Field Printed logo concepts</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600&family=Barlow+Condensed:wght@800&family=IBM+Plex+Mono:wght@500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head>
<body><div class="wrap">
<h3>Logo concepts · 31 Oct 2026</h3>
<h1>Field Printed</h1>
<p class="lead">Three directions, each with a wordmark, an icon and a one-colour version. All lettering is converted to outlines, so the SVGs look the same on any machine with no fonts installed.</p>

<div class="brief grid2">
  <div>
    <span class="k">The name</span>
    <p>Two plain words. <b>Field</b> is where kit gets used (the airsoft field, the game table, the campsite) and the idea of being field-tested. <b>Printed</b> is the craft. A strong mark shows one of them and lets the name carry the other, or fuses both.</p>
    <span class="k">Positioning</span>
    <p>Tested hobby kit, no tat. The mark should feel like a tool or a kit label, not a toy.</p>
    <span class="k">The category</span>
    <p>Printing channels lean on nozzles, cubes and Benchy boats in bright primary colours. Field Printed sits darker and more utilitarian, closer to outdoor and kit brands.</p>
  </div>
  <div>
    <span class="k">Where it must work</span>
    <ul>
      <li>YouTube avatar: a circle crop, mostly seen at 24–48 px</li>
      <li>Video watermark: one colour, small, bottom right</li>
      <li>Banner and end screens: the wordmark</li>
      <li>Shop and MakerWorld profiles: square and small</li>
      <li>Printed into parts and tags with a 0.4 mm nozzle: no hairlines, no floating islands</li>
      <li>Mailer stamps, stickers and airsoft morale patches: one or two flat colours</li>
    </ul>
  </div>
</div>

{''.join(concept_block(c) for c in CONCEPTS)}

<div class="rec">
  <h2>My pick: 01 Inspection Tag</h2>
  <p>It's the only concept that carries the promise (tested, with a verdict) rather than just the subject. It locks into the Spec Tag system already in the brand book, and it doubles as a product you can print and ship with every order. If you want a mark that reaches further than the kit-and-airsoft world, 02 Layer Field is the safer long-term choice.</p>
</div>

<div class="brief">
  <span class="k">Files</span>
  <p class="files">Per concept: _wordmark.svg (full colour on Field Black) · _icon.svg (512 × 512, avatar-ready) · _one-colour.svg (black, transparent) · _icon-one-colour.svg (for the watermark). To recolour a one-colour file, change its fill to any single colour, e.g. #EEE9DD for the watermark.</p>
</div>
</div></body></html>
"""

with open(OUT, "w") as fh:
    fh.write(html)
print(OUT, len(html))
