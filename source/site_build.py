"""Build the Field Printed site: home, shop and custom parts pages.

Usage: python3 -I site_build.py <font_dir> <kit_dir> <out_dir>
Writes:
  <out_dir>/site/index.html, shop.html, request.html   for Netlify (the form works there)
"""
import base64
import html
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR, KIT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], FONT_DIR, os.path.join(OUT, "_tmp")]
sys.path.insert(0, HERE)
import brandkit as K  # noqa: E402
from build import circle, union, diff, fit_icon, d_of  # noqa: E402
from fontTools import subset  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

os.makedirs(os.path.join(OUT, "site"), exist_ok=True)


# ---------------------------------------------------------------- assets
def inline_svg(rel, label, strip_bg=False, crop=0):
    with open(os.path.join(KIT, rel)) as fh:
        s = fh.read()
    s = re.sub(r"<title>.*?</title>\s*", "", s)
    if strip_bg:
        s = re.sub(r'\s*<rect width="[^"]+" height="[^"]+" fill="#1C1F1D"/>', "", s)
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s)
    w, h = float(m.group(1)), float(m.group(2))
    if crop:
        s = s.replace(m.group(0), f'viewBox="{crop} {crop} {w - 2 * crop:g} {h - 2 * crop:g}"')
    s = re.sub(r'\s(width|height)="[^"]+"', "", s, count=2)
    s = s.replace("<svg ", f'<svg role="img" aria-label="{label}" ', 1)
    return re.sub(r"\n\s*", "", s)


def die_icon():
    size = 300
    body = K.chamfer_rect(256 - size / 2, 256 - size / 2, size, size, 0.266 * size * 0.6)
    pips = [circle(x, y, 26) for x, y in ((176, 176), (336, 176), (176, 336), (336, 336))]
    centre_hole = circle(256, 256, 38)
    centre = circle(256, 256, 26)
    body = diff(body, centre_hole, *pips)
    b, c = fit_icon([body, centre], radius=200)
    return ('<svg role="img" aria-label="Tabletop" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
            f'<path fill="#EEE9DD" d="{d_of(b)}"/><path fill="#F4C21B" d="{d_of(c)}"/></svg>')


def stencil_woff2():
    font = TTFont(os.path.join(FONT_DIR, "BigShouldersStencilDisplay-Black.ttf"))
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern"]
    sub = subset.Subsetter(opts)
    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,·?!&-'’£/:×–()\"″"
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


LOGO = inline_svg("logo/field-printed_logo.svg", "Field Printed", strip_bg=True, crop=72)
FAV = inline_svg("logo/field-printed_icon.svg", "Field Printed")
MARK = inline_svg("logo/field-printed_icon.svg", "Field Printed", strip_bg=True, crop=64)
ICON_KIT = inline_svg("icons/format_field-kit.svg", "Airsoft kit")
ICON_FIX = inline_svg("icons/format_fix-it.svg", "Repair parts")
ICON_DIE = die_icon()
FONT = stencil_woff2()
FAVICON = "data:image/svg+xml;base64," + base64.b64encode(FAV.encode()).decode()

TITLE = "Custom 3D printing, made to order in the UK | Field Printed"
DESC = "Replacement parts, household fixes, organisers, minis and models you found online, 3D printed to order in the UK. Send a photo, link or STL for a quote."

STYLE = """
/* Layout: one narrow column like a kit label, on a faint build-plate grid. Dark by design. */
@font-face{font-family:"FP Stencil";src:url(data:font/woff2;base64,__FONT__) format("woff2");font-weight:900;font-display:swap}
:root{
  --bg:#1C1F1D; --raised:#232724; --line:#363B37; --grid:#222724;
  --paper:#EEE9DD; --muted:#A9A597; --coyote:#B39B70; --olive:#5A6332;
  --yellow:#F4C21B; --yellow-hi:#F7CD45; --red:#C8432B; --red-text:#E8705F; --ink-on-yellow:#1C1F1D; --faint:#7D7A70;
  --ease:cubic-bezier(.22,1,.36,1);
  --display:"FP Stencil","Big Shoulders Stencil Display",Impact,"Arial Narrow",sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace;
  color-scheme:dark;
  padding-top:env(safe-area-inset-top,0px); padding-bottom:env(safe-area-inset-bottom,0px);
}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--paper);font:500 15px/1.6 var(--mono);
  background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);
  background-size:40px 40px;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.wrap{max-width:620px;margin:0 auto;padding-block:40px 64px;display:flex;flex-direction:column;gap:48px}
a{color:inherit}
:focus-visible{outline:2px solid var(--yellow);outline-offset:3px}
.label{font:500 13px/1.2 var(--mono);color:var(--coyote);margin:0}
h2{font:900 32px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;margin:8px 0 0;text-wrap:balance}

/* top menu and page headers */
.top{display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid var(--line);margin-bottom:-16px}
.top a{display:flex;align-items:center;min-height:44px;padding:0 10px;font:500 14px/1 var(--mono);color:var(--muted);text-decoration:none;transition:color 150ms var(--ease)}
.top a:first-child{padding-left:0}
.top a:hover{color:var(--paper)}
.top a[aria-current=page]{color:var(--paper);box-shadow:inset 0 -2px 0 var(--yellow)}
.head{display:flex;flex-direction:column;gap:8px}
h1{font:900 44px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;margin:0;text-wrap:balance}
.head .intro{margin-top:4px;color:var(--muted)}
.item .body{margin:0;font-size:14px;line-height:1.5}
.more{display:flex;flex-direction:column;gap:12px;padding:20px;border:1px dashed var(--line)}
.more p{margin:0;font-size:14px;color:var(--muted);max-width:52ch}
.more .act{align-self:flex-start}

/* masthead */
.mast{display:flex;flex-direction:column;gap:12px}
.mast .logo{width:100%;max-width:520px;height:auto;display:block}
.tagline{font:600 13px/1 var(--mono);letter-spacing:.12em;color:var(--coyote);margin:4px 0 0}
.intro{margin:0;max-width:52ch;color:var(--paper)}

/* links */
.links{display:flex;flex-direction:column;gap:8px}
.link{display:grid;grid-template-columns:7.5rem 1fr auto;align-items:center;gap:12px;min-height:56px;padding:0 20px;
  background:var(--raised);border:1px solid var(--line);text-decoration:none;transition:border-color 150ms var(--ease),transform 150ms var(--ease),background-color 150ms var(--ease)}
.link .k{font:600 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.link .t{font:900 22px/1 var(--display);letter-spacing:.07em;text-transform:uppercase}
.link .go{font:500 14px/1 var(--mono);color:var(--muted)}
.link:hover{border-color:var(--paper);transform:translateY(-1px)}
.link.primary{background:var(--yellow);border-color:var(--yellow);color:var(--ink-on-yellow);
  clip-path:polygon(12px 0,100% 0,100% 100%,12px 100%,0 calc(100% - 12px),0 12px)}
.link.primary:hover{background:var(--yellow-hi);border-color:var(--yellow-hi)}
.link.primary .k,.link.primary .go{color:var(--ink-on-yellow)}
.link.soon{cursor:default;opacity:.62}
.link.soon:hover{border-color:var(--line);transform:none}
.link.soon .go{font-size:11px;letter-spacing:.08em;text-transform:uppercase}

/* product lines */
.lines{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:20px}
.line{background:var(--raised);border:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:8px;min-width:0}
.line svg{width:56px;height:56px;display:block;margin:-4px 0 0 -4px}
.line.wide{grid-column:1/-1;display:grid;grid-template-columns:80px 1fr;column-gap:16px;align-items:center}
.line.wide svg{grid-row:span 2;width:80px;height:80px;margin:0}
.line.wide h3{font-size:26px;align-self:end}
.line.wide p{align-self:start;font-size:14px;color:var(--paper)}
.line h3{font:900 21px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;margin:0}
.line p{margin:0;font-size:13px;line-height:1.55;color:var(--muted)}
.rule{margin:16px 0 0;font-size:14px;color:var(--muted)}
.rule b{color:var(--paper);font-weight:600}

/* steps */
.steps{list-style:none;margin:20px 0 0;padding:0;display:grid;gap:12px;counter-reset:s}
.steps li{display:grid;grid-template-columns:40px 1fr;gap:12px;align-items:baseline;counter-increment:s}
.steps li::before{content:counter(s,decimal-leading-zero);font:500 13px/1 var(--mono);color:var(--coyote)}
.steps b{font-weight:600}

/* request form: a job ticket */
.ticket{margin-top:20px;background:var(--raised);border:1px solid var(--line)}
.ticket-head{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:12px 20px;border-bottom:1px dashed var(--line);
  font:600 11px/1.4 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
form{padding:20px;display:flex;flex-direction:column;gap:20px}
.field{display:flex;flex-direction:column;gap:8px;min-width:0}
.field>label,.field>.legend{font:500 14px/1.3 var(--mono);color:var(--paper)}
.opt{color:var(--muted);font-weight:400}
.hint{font-size:13px;color:var(--muted);margin:0}
input[type=text],input[type=email],input[type=number],textarea{
  width:100%;font:500 15px/1.4 var(--mono);color:var(--paper);background:var(--bg);border:1px solid var(--line);
  border-radius:0;padding:12px;transition:border-color 150ms var(--ease)}
textarea{min-height:120px;resize:vertical}
input::placeholder,textarea::placeholder{color:var(--faint)}
input:focus,textarea:focus{outline:none;border-color:var(--yellow)}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
fieldset.field{border:0;margin:0;padding:0;min-width:0}
fieldset.field legend{padding:0;margin-bottom:8px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{position:relative}
.chip input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
.chip>span{display:block;padding:8px 12px;border:1px solid var(--line);background:var(--bg);font-size:14px;cursor:pointer;transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.chip:hover>span{border-color:var(--muted)}
.chip input:checked+span{background:var(--paper);color:var(--bg);border-color:var(--paper);font-weight:600}
.chip input:focus-visible+span{outline:2px solid var(--yellow);outline-offset:2px}
.note{margin:0;padding:12px;border-left:3px solid var(--coyote);background:var(--bg);font-size:13px;color:var(--paper)}
.photos{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.thumb{position:relative;width:80px;height:80px;border:1px solid var(--line);background:var(--bg)}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.thumb button{position:absolute;top:-8px;right:-8px;width:24px;height:24px;border:0;background:var(--paper);color:var(--bg);
  font:600 14px/1 var(--mono);cursor:pointer}
.add{display:inline-flex;align-items:center;gap:8px;padding:12px 16px;border:1px dashed var(--muted);background:transparent;
  color:var(--paper);font:500 13px/1 var(--mono);cursor:pointer;transition:border-color 150ms var(--ease)}
.add:hover{border-color:var(--paper)}
.add[hidden]{display:none}
.submit{display:flex;flex-direction:column;gap:12px;padding-top:4px}
.btn{align-self:flex-start;border:0;background:var(--yellow);color:var(--ink-on-yellow);font:900 22px/1 var(--display);
  letter-spacing:.07em;text-transform:uppercase;padding:16px 28px 16px 36px;cursor:pointer;
  clip-path:polygon(12px 0,100% 0,100% 100%,12px 100%,0 calc(100% - 12px),0 12px);
  transition:background-color 150ms var(--ease),transform 120ms var(--ease)}
.btn:hover{background:var(--yellow-hi)}
.btn:active{transform:scale(.98)}
.btn[disabled]{opacity:.6;cursor:progress}
.status{margin:0;font-size:14px}
.status.err{padding:12px;border-left:3px solid var(--red);background:var(--bg)}
.privacy{margin:0;font-size:12px;color:var(--muted)}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.done{padding:32px 20px;display:flex;flex-direction:column;gap:12px}
.done h3{font:900 30px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;margin:0;color:var(--yellow)}
.done p{margin:0;max-width:48ch}
.done > div{display:flex;flex-direction:column;gap:12px}
.btn.pay{display:inline-block;text-decoration:none}
.done .small{font-size:13px;color:var(--muted)}
.preview{margin:20px 20px 0;padding:12px;border:1px dashed var(--coyote);font-size:12px;color:var(--coyote)}

footer{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:20px;
  font-size:12px;color:var(--muted)}

/* approved kit */
.approved{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:20px}
.item{background:var(--raised);border:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:12px;min-width:0}
.pass{align-self:flex-start;background:var(--yellow);color:var(--ink-on-yellow);font:900 15px/1 var(--display);letter-spacing:.08em;
  padding:6px 12px 6px 16px;clip-path:polygon(8px 0,100% 0,100% 100%,8px 100%,0 calc(100% - 8px),0 8px)}
.item h3{font:900 22px/1.05 var(--display);letter-spacing:.06em;text-transform:uppercase;margin:0;text-wrap:balance}
.item .spec{font:500 13px/1.4 var(--mono);color:var(--coyote);margin:0;font-variant-numeric:tabular-nums}
.item .fits{margin:0;font-size:14px;line-height:1.45}
.item .credit{margin:0;font:500 12px/1.3 var(--mono);color:var(--muted)}
.opts{border:0;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.opts legend{font:500 12px/1 var(--mono);color:var(--muted);padding:0;margin-bottom:8px}
.opt{display:flex;align-items:center;gap:8px;font:500 14px/1.3 var(--mono)}
.opt input{width:18px;height:18px;margin:0;accent-color:var(--yellow)}
.opt label{cursor:pointer;padding:4px 0}
.gal{position:relative;margin:-20px -20px 4px;background:var(--bg)}
.track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}
.track::-webkit-scrollbar{display:none}
.shot{flex:0 0 100%;scroll-snap-align:start;border:0;padding:0;background:none;cursor:zoom-in;aspect-ratio:4/3}
.shot img{width:100%;height:100%;object-fit:cover;display:block}
.gal .nav{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:44px;border:0;background:rgba(28,31,29,.8);color:var(--paper);font:500 28px/1 var(--mono);cursor:pointer}
.gal .prev{left:0}.gal .next{right:0}
.gal .count{position:absolute;right:8px;bottom:8px;background:rgba(28,31,29,.85);color:var(--paper);font:500 12px/1 var(--mono);padding:6px 8px}
#lightbox{border:0;padding:0;background:var(--bg);color:var(--paper);max-width:min(96vw,1400px);max-height:94vh}
#lightbox::backdrop{background:rgba(0,0,0,.85)}
#lightbox img{display:block;max-width:100%;max-height:calc(94vh - 60px);margin:0 auto;object-fit:contain}
.lb-bar{display:flex;align-items:center;gap:8px;padding:8px}
.lb-bar button{min-width:44px;height:44px;border:1px solid var(--line);background:var(--raised);color:var(--paper);font:500 16px/1 var(--mono);cursor:pointer;padding:0 12px}
.lb-bar #lb-count{flex:1;text-align:center;font:500 13px/1 var(--mono)}
.cardpic{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
.work{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:20px}
@media (max-width:560px){.work{grid-template-columns:repeat(2,1fr)}}
.work figure{margin:0;display:flex;flex-direction:column;gap:8px;min-width:0}
.work .shot{aspect-ratio:1/1;border:1px solid var(--line);flex:none;width:100%;position:relative;overflow:hidden}
.work .shot img{position:absolute;inset:0}
.work figcaption{font-size:12px;line-height:1.4;color:var(--muted)}
.item .price{font:600 18px/1 var(--mono);margin:0;font-variant-numeric:tabular-nums}
.item .note{border-left-color:var(--line);font-size:13px;color:var(--muted)}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
.act{display:inline-block;padding:8px 12px;border:1px solid var(--line);background:var(--bg);color:var(--paper);
  font:500 13px/16px var(--mono);text-decoration:none;cursor:pointer;transition:border-color 150ms var(--ease)}
.act:hover{border-color:var(--paper)}
.act.buy{background:var(--paper);color:var(--bg);border-color:var(--paper)}
.empty{margin-top:20px;padding:20px;border:1px dashed var(--line);display:flex;flex-direction:column;gap:8px}
.empty b{font:900 22px/1 var(--display);letter-spacing:.07em;text-transform:uppercase}
.empty p{margin:0;color:var(--muted);font-size:14px;max-width:52ch}
@media (max-width:560px){
  .lines{grid-template-columns:1fr}
  .approved{grid-template-columns:1fr}
  .line,.line.wide{display:grid;grid-template-columns:48px 1fr;column-gap:12px;align-items:start}
  .line svg,.line.wide svg{grid-row:span 2;width:48px;height:48px;margin:0}
  .line.wide h3{font-size:21px}
  .row2{grid-template-columns:1fr}
  .link{grid-template-columns:104px 1fr auto;padding:0 16px}
  .link .t{font-size:20px}
  h2{font-size:28px}
  h1{font-size:36px}
}
/* ---------- device-aware tweaks (data-device / data-input are set by device.js) */
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.err-msg{margin:0;font-size:13px;color:var(--red-text)}
[aria-invalid=true]{border-color:var(--red)!important}
fieldset[aria-invalid] .chip>span,.chips:has(input[aria-invalid]) .chip>span{border-color:var(--red)}
select{width:100%;font:500 15px/1.4 var(--mono);color:var(--paper);background-color:var(--bg);border:1px solid var(--line);border-radius:0;padding:12px;-webkit-appearance:none;-moz-appearance:none;appearance:none;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath fill='%23A9A597' d='M0 0l5 6 5-6z'/%3E%3C/svg%3E");
  background-position:right 14px center;background-size:10px 6px;background-repeat:no-repeat}
select:focus{outline:none;border-color:var(--yellow)}
select{padding-right:36px;text-overflow:ellipsis}
label .opt,.legend .opt,summary .opt{display:inline}
#st-app{display:flex;flex-direction:column;gap:40px}
.row3{display:grid;grid-template-columns:1.2fr 1.2fr .6fr;gap:16px;margin-top:16px}
details.extra{border:1px dashed var(--line);padding:12px 16px}
details.extra summary{cursor:pointer;font-size:14px;min-height:28px;display:flex;align-items:center;gap:8px;list-style:none}
details.extra summary::-webkit-details-marker{display:none}
details.extra summary::before{content:"+";color:var(--yellow);font-weight:700;width:12px}
details.extra[open] summary::before{content:"−"}
html[data-device=phone] .ticket form{padding:16px;gap:16px}
html[data-device=phone] .btn{align-self:stretch;text-align:center}
html[data-input=touch] .chip>span{padding:12px 14px}

/* ---------- project gallery */
.projects{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px 12px}
.proj{display:flex;flex-direction:column;gap:8px;text-decoration:none;color:inherit;min-width:0}
.proj-pic{position:relative;display:block;aspect-ratio:1/1;border:1px solid var(--line);background:var(--raised);overflow:hidden;transition:border-color 150ms var(--ease)}
.proj.multi .proj-pic{box-shadow:5px 5px 0 -1px var(--bg),5px 5px 0 0 var(--line)}
.proj-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:transform 300ms var(--ease)}
.proj:hover .proj-pic{border-color:var(--paper)}
.proj:hover .proj-pic img{transform:scale(1.03)}
.proj-n{position:absolute;left:0;bottom:0;background:var(--bg);color:var(--paper);font:600 11px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;
  padding:6px 12px 6px 8px;clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,0 100%)}
.proj.multi .proj-n{background:var(--yellow);color:var(--ink-on-yellow)}
.proj-t{font-size:13px;line-height:1.35}
.proj:hover .proj-t{text-decoration:underline;text-underline-offset:3px}
html[data-device=phone] .projects{grid-template-columns:repeat(2,1fr)}

.album{border:0;padding:0;margin:auto;background:var(--bg);color:var(--paper);width:min(1180px,96vw);height:min(800px,92vh);max-width:none;max-height:none;overflow:hidden}
.album[open]{display:grid;grid-template-columns:minmax(0,1fr) 340px}
.album::backdrop{background:rgba(0,0,0,.85)}
.al-stage{position:relative;min-height:0;background:var(--bg)}
.al-track{display:flex;height:100%;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain}
.al-track::-webkit-scrollbar{display:none}
.al-slide{flex:0 0 100%;margin:0;scroll-snap-align:center;scroll-snap-stop:always;display:flex;align-items:center;justify-content:center;min-width:0}
.al-slide img{max-width:100%;max-height:100%;object-fit:contain;display:block}
.al-nav{position:absolute;top:50%;transform:translateY(-50%);width:48px;height:56px;border:0;background:rgba(28,31,29,.85);color:var(--paper);font:500 30px/1 var(--mono);cursor:pointer;
  clip-path:polygon(10px 0,100% 0,100% 100%,10px 100%,0 calc(100% - 10px),0 10px);transition:background-color 150ms var(--ease)}
.al-nav:hover:not([disabled]){background:var(--yellow);color:var(--ink-on-yellow)}
.al-nav[disabled]{opacity:.3;cursor:default}
.al-prev{left:12px}.al-next{right:12px}
.al-count{position:absolute;left:12px;bottom:12px;background:rgba(28,31,29,.85);font:500 12px/1 var(--mono);padding:8px 10px}
.al-count:empty{display:none}
.al-info{background:var(--raised);border-left:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:12px;overflow-y:auto;min-height:0}
.al-top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.al-close{min-height:44px;padding:0 14px;border:1px solid var(--line);background:var(--bg);color:var(--paper);font:500 13px/1 var(--mono);cursor:pointer}
.al-close:hover{border-color:var(--paper)}
.al-info h2{margin:0;font-size:30px}
.al-caption{margin:0;font-size:13px;color:var(--coyote)}
.al-thumbs{display:flex;flex-wrap:wrap;gap:8px}
.al-thumb{width:64px;height:64px;padding:0;border:1px solid var(--line);background:var(--bg);cursor:pointer;opacity:.6;transition:opacity 150ms var(--ease),border-color 150ms var(--ease)}
.al-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.al-thumb:hover,.al-thumb[aria-current]{opacity:1}
.al-thumb[aria-current]{border-color:var(--yellow);box-shadow:inset 0 0 0 1px var(--yellow)}
.al-summary,.al-notes{margin:0;font-size:14px;line-height:1.55}
.al-notes{color:var(--muted)}
.al-spec{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 16px;font-size:13px;padding:12px 0;border-block:1px dashed var(--line)}
.al-spec dt{color:var(--coyote)}.al-spec dd{margin:0}
.al-info .act.buy{align-self:flex-start;margin-top:auto}
html[data-input=touch] .al-nav{display:none}
@media (max-width:640px){
  .album{width:100vw;height:100dvh;max-height:none;margin:0}
  .album[open]{grid-template-columns:1fr;grid-template-rows:minmax(0,1fr) auto}
  .al-info{border-left:0;border-top:1px solid var(--line);max-height:46dvh;padding:16px;padding-bottom:max(16px,env(safe-area-inset-bottom))}
  .al-info h2{font-size:24px}
  .al-thumb{width:52px;height:52px}
  .projects{grid-template-columns:repeat(2,1fr)}
}

/* ---------- checkout panel: side drawer on desktop, bottom sheet on a phone */
.sheet{border:0;padding:0;margin:0 0 0 auto;background:var(--raised);color:var(--paper);width:min(460px,100vw);height:100dvh;max-width:none;max-height:none;
  border-left:1px solid var(--line)}
.sheet[open]{display:flex;animation:sheet-in 220ms var(--ease)}
.sheet::backdrop{background:rgba(0,0,0,.7)}
@keyframes sheet-in{from{transform:translateX(24px);opacity:0}}
.sheet form{padding:0;gap:0;display:flex;flex-direction:column;flex:1;min-height:0;width:100%}
.sheet-head{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 20px;border-bottom:1px dashed var(--line)}
.sheet-body{flex:1;overflow-y:auto;padding:20px;display:flex;flex-direction:column;gap:18px;overscroll-behavior:contain}
.co-sum{display:grid;grid-template-columns:72px 1fr;gap:14px;align-items:center}
.co-sum:not(:has(img)){grid-template-columns:1fr}
.co-sum img{width:72px;height:72px;object-fit:cover;border:1px solid var(--line);display:block}
.co-sum h2{margin:0;font-size:26px}
.co-sum .spec{margin:4px 0 0;font-size:13px;color:var(--coyote)}
.co-sum .hint{margin-top:2px}
.sheet-foot{display:grid;grid-template-columns:auto 1fr auto;align-items:end;gap:12px 16px;padding:14px 20px;padding-bottom:max(14px,env(safe-area-inset-bottom));
  border-top:1px solid var(--line);background:var(--raised)}
.sheet-foot .btn{font-size:19px;padding:14px 20px 14px 26px;white-space:nowrap}
.co-qty-field{gap:6px}
.co-qty-field label{font-size:12px;color:var(--muted)}
.qty{display:inline-flex;border:1px solid var(--line);background:var(--bg)}
.qty button{width:40px;height:44px;border:0;background:none;color:var(--paper);font:600 18px/1 var(--mono);cursor:pointer}
.qty button[disabled]{opacity:.35;cursor:default}
.qty input{width:44px;border:0;border-inline:1px solid var(--line);text-align:center;padding:0;font:600 15px/1 var(--mono);-moz-appearance:textfield}
.qty input::-webkit-inner-spin-button,.qty input::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}
.co-total{display:flex;flex-direction:column;gap:2px;align-items:flex-end}
.co-total .hint{font-size:12px}
.co-total b{font:600 22px/1 var(--mono);font-variant-numeric:tabular-nums}
.sheet .done{padding:24px 20px}
.paybar{position:sticky;bottom:12px;z-index:5;display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;background:var(--raised);border:1px solid var(--yellow)}
.paybar span{flex:1;font-size:14px}
.paybar-x{width:36px;height:36px;border:1px solid var(--line);background:var(--bg);color:var(--paper);cursor:pointer;font:500 16px/1 var(--mono)}
@media (max-width:640px){
  .sheet{margin:auto 0 0;width:100vw;height:auto;max-height:92dvh;border-left:0;border-top:1px solid var(--line);
    clip-path:polygon(16px 0,100% 0,100% 100%,0 100%,0 16px)}
  .sheet[open]{animation-name:sheet-up}
  .sheet-body{padding:16px}
  .sheet-foot{grid-template-columns:auto 1fr;padding-inline:16px}
  .sheet-foot .btn{grid-column:1/-1;align-self:stretch;text-align:center}
  .row3{grid-template-columns:1fr 1fr}
  .row3 .field:first-child{grid-column:1/-1}
}
@keyframes sheet-up{from{transform:translateY(32px);opacity:0}}

/* ---------- staff page */
.wrap.wrap-wide{max-width:1080px}
.st-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;border:1px solid var(--line);background:var(--raised);font-size:14px}
.board{margin-top:20px;padding:20px;background:var(--raised);border:1px solid var(--line);display:flex;flex-direction:column;gap:12px}
.bd-line{margin:0;display:flex;align-items:center;gap:10px;font-size:14px}
.dot{width:10px;height:10px;flex:none;background:var(--faint);clip-path:polygon(3px 0,100% 0,100% 100%,0 100%,0 3px)}
.dot.ok{background:#8C9A52}.dot.bad{background:var(--red-text)}.dot.warn{background:var(--yellow)}
.st-tools{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:20px}
.tabs{display:flex;gap:4px}
.tabs button{min-height:44px;padding:0 16px;background:none;border:1px solid var(--line);color:var(--paper);font:500 14px/1 var(--mono);cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--paper);color:var(--bg);border-color:var(--paper)}
.st-list{margin-top:16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;align-items:start}
.oc{background:var(--raised);border:1px solid var(--line);padding:18px;display:flex;flex-direction:column;gap:10px;min-width:0}
.oc.is-new{border-color:var(--yellow)}
.oc.is-closed{opacity:.65}
.oc-top{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.badge{font:700 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;padding:6px 8px;border:1px solid var(--line)}
.badge.order{background:var(--yellow);color:var(--ink-on-yellow);border-color:var(--yellow)}
.badge.enquiry{border-color:var(--coyote);color:var(--coyote)}
.badge.stage{border-color:var(--olive);color:var(--paper);background:var(--olive)}
.oc-when{margin-left:auto;font-size:12px;color:var(--muted)}
.oc h3{margin:0;font:900 22px/1.05 var(--display);letter-spacing:.05em;text-transform:uppercase;overflow-wrap:anywhere}
.oc .price{margin:0;font:600 18px/1 var(--mono);color:var(--yellow)}
.oc .who{margin:0;font-size:14px;overflow-wrap:anywhere}
.oc .who span{color:var(--muted)}
.oc dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:13px}
.oc dt{color:var(--muted)}.oc dd{margin:0;overflow-wrap:anywhere}
.oc .details{margin:0;font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere;border-left:2px solid var(--line);padding-left:12px}
html[data-device=phone] .oc .details.clamp{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.oc .more-btn{align-self:flex-start;background:none;border:0;padding:0;color:var(--coyote);font:500 13px/1.4 var(--mono);text-decoration:underline;cursor:pointer}
.oc .photos a{display:inline-flex;align-items:center;min-height:36px;padding:0 10px;border:1px solid var(--line);text-decoration:none;font-size:13px}
.st-views{margin-top:-24px}
.pr-form{padding:0;gap:16px;margin-top:20px}
.pr-group{background:var(--raised);border:1px solid var(--line);padding:18px 20px;display:flex;flex-direction:column;gap:12px}
.pr-group h3{margin:0;font:900 22px/1 var(--display);letter-spacing:.06em;text-transform:uppercase}
.pr-group>.hint{max-width:70ch}
.pr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}
.pr-field{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--muted)}
.pr-field input{padding:10px;font-size:15px}
.pr-unit{display:flex;align-items:center;gap:6px}
.pr-unit span{font-size:13px;color:var(--muted);white-space:nowrap}
.pr-table{width:100%;border-collapse:collapse;font-size:13px}
.pr-table th,.pr-table td{text-align:left;padding:6px 8px 6px 0;border-bottom:1px dashed var(--line);vertical-align:middle}
.pr-table thead th{font-weight:500;color:var(--coyote)}
.pr-table input[type=number]{width:96px;padding:8px}
.pr-table input[type=checkbox]{width:20px;height:20px;accent-color:var(--yellow)}
.pr-rule{font-size:12px;color:var(--muted);white-space:nowrap}
.pr-rule.diff{color:var(--yellow)}
.pr-rule button{margin-left:6px;padding:4px 8px;font-size:12px}
.pr-bar{position:sticky;bottom:12px;z-index:5;display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:16px;padding:12px 16px;background:var(--raised);border:1px solid var(--yellow)}
.pr-bar .btn{font-size:18px;padding:12px 20px 12px 26px}
.handoff{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding-top:12px;border-top:1px dashed var(--line)}
.handoff .field{gap:4px}
.handoff label{font-size:12px;color:var(--muted)}
.handoff select,.handoff input{padding:10px;font-size:14px}
.handoff .wide{grid-column:1/-1}
.handoff .row{grid-column:1/-1;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.handoff .saved{font-size:12px;color:var(--muted)}
.ob-head{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
.stats{display:flex;gap:24px;flex-wrap:wrap}
.stat{display:flex;flex-direction:column;gap:4px}
.stat b{font:900 34px/0.9 var(--display);letter-spacing:.05em;font-variant-numeric:tabular-nums}
.stat span{font-size:12px;color:var(--muted)}
.stat.money b{color:var(--yellow)}
.st-right{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.checked{font-size:13px;color:var(--muted);display:inline-flex;align-items:center;gap:8px;margin-right:4px}
#sound[aria-pressed=true]{border-color:var(--yellow);color:var(--yellow)}
.badge.new{border-color:var(--yellow);color:var(--yellow)}
.oc .done-btn{min-height:44px;border:1px solid var(--paper);background:var(--paper);color:var(--bg);font:700 14px/1 var(--mono);cursor:pointer}
.oc.is-closed .done-btn{background:none;color:var(--paper)}
.oc .done-btn[disabled]{opacity:.6;cursor:progress}
html[data-device=phone] .stats{gap:16px;width:100%;justify-content:space-between}
html[data-device=phone] .stat b{font-size:28px}
@media (max-width:640px){.st-list{grid-template-columns:1fr}.handoff{grid-template-columns:1fr}.st-tools .tabs{width:100%}.st-tools .tabs button{flex:1;padding:0 8px}}

/* ---------- part codes, reorder, specs (shop) */
.item .code{margin:0;font:500 12px/1.3 var(--mono);color:var(--muted)}
.item .code b{color:var(--paper);font-weight:600;letter-spacing:.04em}
.code-form{padding:0;flex-direction:row;gap:8px;margin-top:16px;flex-wrap:wrap}
.code-form input{flex:1 1 220px;text-transform:uppercase;letter-spacing:.06em}
.code-form .btn{font-size:18px;padding:12px 20px 12px 26px}
#code-out{margin-top:16px}
#code-out>p{margin:0 0 12px}
.code-hit{background:var(--raised);border:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:10px}
.code-hit h3{margin:0;font:900 24px/1 var(--display);letter-spacing:.06em;text-transform:uppercase}
.code-hit .spec{margin:0;font-size:13px;color:var(--coyote)}
.revs{list-style:none;margin:0;padding:0;display:grid;gap:6px;font-size:13px}
.revs li{display:grid;grid-template-columns:36px 1fr;gap:8px}
.revs b{color:var(--yellow)}
.spec-table{width:100%;border-collapse:collapse;font-size:13px;margin-top:12px}
.spec-table th,.spec-table td{text-align:left;vertical-align:top;padding:8px 12px 8px 0;border-bottom:1px dashed var(--line)}
.spec-table thead th{font-weight:500;color:var(--coyote)}
.spec-table tbody th{font-weight:600}
.spec-table td.n{white-space:nowrap;font-variant-numeric:tabular-nums}
.scroll-x{overflow-x:auto;margin:0 -2px}
.expect{display:flex;flex-direction:column;gap:12px;margin-top:20px}
.expect details.extra p{margin:12px 0 0;font-size:14px;max-width:60ch}
.expect details.extra .hint{font-size:12px}
.layers{display:block;width:100%;max-width:360px;height:auto;margin-top:12px}
.mtm{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:20px}
.mtm a.item{text-decoration:none;transition:border-color 150ms var(--ease)}
.mtm a.item:hover{border-color:var(--paper)}
.mtm .price{color:var(--yellow)}
.tools .item{gap:8px}
.tools .item .act{align-self:flex-start;margin-top:auto}
.tools .item:hover .act{border-color:var(--paper)}

/* ---------- estimator and fit-slice (custom parts) */
.est-body{padding:20px;display:flex;flex-direction:column;gap:20px}
.drop{display:flex;flex-direction:column;gap:6px;align-items:flex-start;padding:24px 20px;border:1px dashed var(--muted);background:var(--bg);cursor:pointer;transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.drop b{font:900 22px/1 var(--display);letter-spacing:.07em;text-transform:uppercase}
.drop span{font-size:13px;color:var(--muted)}
.drop:hover,.drop.over{border-color:var(--yellow)}
.drop.over{background:var(--raised)}
.drop.has b{font-size:16px}
#est-file:focus-visible+.drop,.drop:focus-within{outline:2px solid var(--yellow);outline-offset:3px}
.row3e{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
input[type=range]{width:100%;accent-color:var(--yellow)}
.est-out{border-top:1px dashed var(--line);padding-top:20px}
.est-fit{margin:0 0 12px;font-size:13px;color:var(--paper);padding-left:12px;border-left:3px solid var(--olive)}
.est-fit.warn{border-left-color:var(--red)}
.est-lines{margin:0;display:flex;flex-direction:column}
.est-line{display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:8px 0;border-bottom:1px dashed var(--line)}
.est-line dt{display:flex;flex-direction:column;gap:2px;min-width:0}
.est-line dt b{font-weight:600;font-size:14px}
.est-line dt span{font-size:12px;color:var(--muted)}
.est-line dd{margin:0;font:600 15px/1 var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
.est-total{display:flex;justify-content:space-between;align-items:baseline;padding:14px 0 6px}
.est-total span{font-size:13px;color:var(--muted)}
.est-total b{font:900 40px/1 var(--display);letter-spacing:.04em;color:var(--yellow);font-variant-numeric:tabular-nums}
.est-out .hint{margin-bottom:8px}
.est-out .act.buy{margin-top:8px}
.attached{display:flex;flex-direction:column;gap:8px;align-items:flex-start;border-left-color:var(--yellow)}
.slice-steps{margin-top:12px}
.slice-steps li{font-size:13px}
.check{display:flex;gap:10px;align-items:flex-start;font-size:14px;line-height:1.4;cursor:pointer}
.check input{width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:var(--yellow)}

/* ---------- made to measure */
.subnav{display:flex;gap:8px;flex-wrap:wrap}
.subnav a{padding:10px 14px;border:1px solid var(--line);text-decoration:none;font-size:14px;min-height:44px;display:inline-flex;align-items:center}
.subnav a[aria-current=page]{background:var(--paper);color:var(--bg);border-color:var(--paper);font-weight:600}
.m-grid{display:flex;flex-direction:column;gap:0}
.m-inputs{padding:20px;display:flex;flex-direction:column;gap:20px}
.m-preview{margin:0;padding:20px;border-top:1px dashed var(--line);background:var(--bg);display:flex;flex-direction:column;gap:10px}
.m-preview svg{display:block;width:100%;height:auto;max-height:420px}
.m-preview figcaption{font-size:12px;color:var(--muted)}
#m-svg:empty{display:none}
.m-result{padding:20px;border-top:1px dashed var(--line);display:flex;flex-direction:column;gap:12px}
#m-msgs{display:flex;flex-direction:column;gap:8px}
#m-msgs:empty{display:none}
#m-msgs p{margin:0}
.m-order{border-top:1px solid var(--line)}
.m-order form{padding:20px}
.m-order .done{padding:24px 20px}
@media (max-width:560px){.mtm{grid-template-columns:1fr}.row3e{grid-template-columns:1fr 1fr}.row3e .field:last-child{grid-column:1/-1}.est-total b{font-size:34px}}

/* ---------- jobs filters */
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:4px}
.filters button{min-height:40px;padding:0 14px;border:1px solid var(--line);background:var(--bg);color:var(--paper);font:500 13px/1 var(--mono);cursor:pointer}
.filters button[aria-pressed=true]{background:var(--paper);color:var(--bg);border-color:var(--paper);font-weight:600}
.filters .hint{margin-left:auto}
.al-warn{margin:0;font-size:12px;color:var(--muted);border-left:2px solid var(--coyote);padding-left:10px}

/* compact layout (29 Nov): useful stuff near the top */
.wrap{padding-block:16px 56px;gap:40px}
.top{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-bottom:-20px}
.top::-webkit-scrollbar{display:none}
.top a{flex:none;white-space:nowrap}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.jump a{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;border:1px solid var(--line);background:var(--raised);font:500 13px/1 var(--mono);color:var(--paper);text-decoration:none;transition:border-color 150ms var(--ease)}
.jump a:hover{border-color:var(--paper)}
.jump a.hot{background:var(--yellow);border-color:var(--yellow);color:var(--ink-on-yellow);font-weight:600}
.quick{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.quick a{display:flex;flex-direction:column;justify-content:space-between;gap:10px;min-height:96px;padding:14px;background:var(--raised);border:1px solid var(--line);text-decoration:none;transition:border-color 150ms var(--ease),transform 150ms var(--ease)}
.quick a:hover{border-color:var(--paper);transform:translateY(-1px)}
.quick .k{font:600 11px/1.2 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.quick .t{font:900 21px/1 var(--display);letter-spacing:.06em;text-transform:uppercase}
.quick a.primary{background:var(--yellow);border-color:var(--yellow);color:var(--ink-on-yellow);clip-path:polygon(12px 0,100% 0,100% 100%,12px 100%,0 calc(100% - 12px),0 12px)}
.quick a.primary .k{color:var(--ink-on-yellow)}
.mast.compact{flex-direction:row;flex-wrap:wrap;align-items:flex-end;gap:8px 20px}
.mast.compact .logo{max-width:360px}
.mast.compact .intro{flex-basis:100%;color:var(--muted)}
.links.compact .link{min-height:48px}
.links.compact .link .t{font-size:19px}
.elsewhere{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0}
.elsewhere .k{font:600 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-right:4px}
.elsewhere a{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;border:1px solid var(--line);font:500 13px/1 var(--mono);text-decoration:none}
.elsewhere a:hover{border-color:var(--paper)}
.approved .item{gap:10px}
#approved .shot{aspect-ratio:16/9}
.item .meta b{white-space:nowrap}
.item .top-row{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.item .top-row .price{flex:none;color:var(--yellow)}
.item .meta{margin:0;font:500 12px/1.4 var(--mono);color:var(--muted)}
.item .meta b{color:var(--paper);font-weight:600;letter-spacing:.04em}
.mats{display:flex;flex-wrap:wrap;gap:6px;border:0;margin:0;padding:0}
.mats legend{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.mats .chip>span{padding:7px 10px;font-size:13px}
.tools .item{padding:14px 16px}
.tools .item .body{font-size:13px;color:var(--muted)}
.tools .item h3{font-size:20px}
@media (max-width:560px){
  .wrap{gap:32px}
  h1{font-size:36px}
  .head .intro{font-size:14px}
  .quick{grid-template-columns:1fr 1fr}
  .quick a{min-height:84px;padding:12px}
  .quick .t{font-size:19px}
  .mast.compact .logo{max-width:260px}
  .mast.compact .tagline{display:none}
  .tools{grid-template-columns:1fr 1fr}
  .tools .item{padding:12px}
  .tools .item .body{display:none}
  .tools .item h3{font-size:17px}
  .tools .item .act{display:none}
  .tools .item{min-height:84px}
}

/* homepage for first-time visitors */
.mast.compact .hello{flex-basis:100%;margin:0;font:500 16px/1.45 var(--mono);color:var(--paper);max-width:44ch}
.need{display:flex;flex-direction:column;gap:12px}
.need h1{font-size:30px}
.choices{display:flex;flex-direction:column;gap:8px}
.choices a{display:grid;grid-template-columns:1fr auto;column-gap:12px;row-gap:3px;align-items:center;padding:12px 16px;background:var(--raised);border:1px solid var(--line);text-decoration:none;transition:border-color 150ms var(--ease),transform 150ms var(--ease)}
.choices a:hover{border-color:var(--paper);transform:translateY(-1px)}
.choices .t{font:900 21px/1 var(--display);letter-spacing:.05em;text-transform:uppercase}
.choices .d{grid-column:1;font-size:13px;line-height:1.35;color:var(--muted)}
.choices .go{grid-column:2;grid-row:1/span 2;font:500 16px/1 var(--mono);color:var(--muted)}
.choices a.primary{background:var(--yellow);border-color:var(--yellow);color:var(--ink-on-yellow);clip-path:polygon(12px 0,100% 0,100% 100%,12px 100%,0 calc(100% - 12px),0 12px)}
.choices a.primary .d,.choices a.primary .go{color:var(--ink-on-yellow)}
.how3{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.how3 li{display:flex;align-items:center;gap:8px;font:500 12px/1.3 var(--mono);color:var(--muted)}
.how3 b{flex:none;display:grid;place-items:center;width:24px;height:24px;border:1px solid var(--coyote);color:var(--coyote);font-weight:600}
.proof{display:flex;flex-direction:column;gap:10px}
.proof-head{display:flex;justify-content:space-between;align-items:baseline}
.proof h2{font-size:22px;margin:0}
.proof-head a{font-size:13px;color:var(--muted)}
.thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.thumbs a{display:block;border:1px solid var(--line)}
.thumbs a:hover{border-color:var(--paper)}
.thumbs img{display:block;width:100%;height:auto;aspect-ratio:1}
@media (max-width:560px){
  .mast.compact .hello{font-size:14px}
  .need h1{font-size:26px}
  .choices a{padding:10px 14px}
  .choices .t{font-size:18px}
  .choices .d{font-size:12px}
  .how3 li{font-size:11px;gap:6px}
  .how3 b{width:20px;height:20px}
}

/* ---------- tailored desktop (>= 860px) and mobile (<= 640px) layouts */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:20px;border-bottom:1px solid var(--line);margin-bottom:-12px}
.top-brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none;flex:none;min-height:44px;padding-right:8px}
.top-mark{width:30px;height:30px;display:block;flex:none}
.top-brand span{font:900 20px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;color:var(--paper)}
.top-brand:hover span{color:var(--yellow)}
.topbar .top{border-bottom:0;margin-bottom:0}
.home-hero{display:flex;flex-direction:column;gap:24px}
.est-inputs{display:flex;flex-direction:column;gap:20px;min-width:0}
.req-split{display:flex;flex-direction:column;gap:40px}
.req-aside{display:flex;flex-direction:column;gap:40px;min-width:0}
.m-side{display:flex;flex-direction:column;min-width:0}
.fs-split{display:flex;flex-direction:column;gap:40px}

@media (min-width:641px){
  .wrap{max-width:900px;padding-inline:8px;padding-block:20px 64px;gap:44px}
  .head .intro{max-width:62ch}
  .more{flex-direction:row;align-items:center;justify-content:space-between;gap:24px;padding:22px 24px}
  .more .act{align-self:center;flex:none}
  .thumbs{gap:12px}
  .thumbs a{overflow:hidden}
  .thumbs img{transition:transform 260ms var(--ease)}
  .thumbs a:hover img{transform:scale(1.04)}
}

@media (min-width:860px){
  body{padding-left:max(28px,env(safe-area-inset-left,0px));padding-right:max(28px,env(safe-area-inset-right,0px))}
  .wrap,.wrap.wrap-wide{max-width:1120px;padding-inline:0;padding-block:24px 72px;gap:52px}
  .topbar{padding-bottom:6px;margin-bottom:-8px}
  .top-mark{width:34px;height:34px}
  .top-brand span{font-size:23px}
  .topbar .top{gap:6px;overflow:visible}
  .topbar .top a{padding:0 14px;font-size:14px}
  .topbar .top a:first-child{padding-left:14px}
  h1{font-size:52px}
  h2{font-size:34px}
  .head .intro{font-size:16px;max-width:64ch}

  /* homepage: two-column hero + 2x2 action grid + full-width workflow strip */
  .home-hero{display:grid;grid-template-columns:minmax(0,.88fr) minmax(0,1.12fr);gap:32px 48px;align-items:center}
  .home-hero .mast.compact{flex-direction:column;align-items:flex-start;gap:16px}
  .home-hero .mast.compact .logo{max-width:440px}
  .home-hero .mast.compact .hello{font-size:17px;line-height:1.5;max-width:34ch}
  .home-hero .need{gap:14px}
  .home-hero .need h1{font-size:32px}
  .home-hero .choices{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  .home-hero .choices a{display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;gap:10px;min-height:132px;padding:18px 20px;position:relative}
  .home-hero .choices .t{font-size:22px;padding-right:24px}
  .home-hero .choices .d{font-size:13px;line-height:1.45}
  .home-hero .choices .go{position:absolute;top:18px;right:18px;font-size:16px}
  .home-hero .how3{grid-column:1/-1;gap:24px;padding:18px 0;border-block:1px dashed var(--line)}
  .home-hero .how3 li{font-size:13px;gap:12px}
  .home-hero .how3 b{width:28px;height:28px;font-size:13px}
  .thumbs{gap:16px}
  .proof h2{font-size:26px}
  .links.compact{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
  .links.compact .link{grid-template-columns:1fr auto;grid-template-rows:auto auto;row-gap:6px;padding:18px 20px;min-height:92px}
  .links.compact .link .k{grid-column:1;grid-row:1}
  .links.compact .link .t{grid-column:1;grid-row:2;font-size:22px}
  .links.compact .link .go{grid-column:2;grid-row:1/span 2}

  /* shop, tools, minis, jobs grids */
  .approved{grid-template-columns:repeat(3,1fr);gap:16px;align-items:start}
  #comms .approved{grid-template-columns:repeat(3,1fr);align-items:stretch}
  .approved.minis-grid{grid-template-columns:repeat(4,1fr);align-items:stretch}
  .mtm{gap:16px}
  .mtm.tools{grid-template-columns:repeat(3,1fr);gap:16px}
  .tools .item{padding:20px;min-height:176px}
  .tools .item h3{font-size:22px}
  .projects{grid-template-columns:repeat(4,1fr);gap:20px 16px}
  .code-form{max-width:640px}
  #code-out{max-width:640px}
  .expect{max-width:920px}
  .lines{grid-template-columns:repeat(3,1fr);gap:16px}
  .line.wide{grid-column:auto;display:flex;flex-direction:column;align-items:flex-start;gap:10px}
  .line.wide svg{grid-row:auto;width:56px;height:56px;margin:-4px 0 0 -4px}
  .line.wide h3{font-size:21px;align-self:auto}
  .line.wide p{align-self:auto;font-size:13px;color:var(--muted)}
  .steps.steps-h{grid-template-columns:repeat(3,1fr);gap:20px}
  .steps.steps-h li{display:flex;flex-direction:column;gap:8px;padding:18px 20px;background:var(--raised);border:1px solid var(--line)}

  /* custom parts: side-by-side estimator and request + guide split */
  .est-body{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);gap:28px;align-items:start;padding:24px}
  .est-out{border-top:0;padding-top:0;border-left:1px dashed var(--line);padding-left:28px;position:sticky;top:24px}
  .req-split{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(280px,.65fr);gap:36px;align-items:start}
  .req-aside{position:sticky;top:24px;gap:32px;padding-top:4px}
  .req-aside section{background:var(--raised);border:1px solid var(--line);padding:20px}
  .req-aside h2{font-size:26px}
  .req-aside .steps{margin-top:14px;gap:10px}
  .req-aside .steps li{grid-template-columns:28px 1fr;gap:8px;font-size:13px}

  /* made to measure: CAD-style side-by-side inputs + live drawing */
  .m-grid{display:grid;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);align-items:stretch}
  .m-grid>.ticket-head,.m-grid>.m-order{grid-column:1/-1}
  .m-inputs{padding:24px;border-right:1px dashed var(--line)}
  .m-side .m-preview{border-top:0;padding:24px;flex:1;justify-content:center}
  .m-side .m-result{padding:24px}
  .m-order form{max-width:780px;padding:24px}
  .fs-split{display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);gap:32px;align-items:start}
  .fs-split .est-body{display:flex;flex-direction:column;gap:20px;padding:20px}
  .sheet{width:min(500px,100vw)}
}

@media (max-width:640px){
  .wrap{padding-block:0 48px;gap:28px}
  .topbar{position:sticky;top:0;z-index:20;flex-direction:column;align-items:stretch;gap:0;
    background:rgba(28,31,29,.94);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
    margin-inline:calc(max(16px,env(safe-area-inset-left,0px)) * -1);
    padding-inline:max(16px,env(safe-area-inset-left,0px));margin-bottom:0}
  .top-brand{min-height:38px;padding:8px 0 2px;gap:8px}
  .top-mark{width:24px;height:24px}
  .top-brand span{font-size:18px}
  .is-home .top-brand{display:none}
  .topbar .top{gap:0;justify-content:space-between;margin-inline:0;padding-inline:0}
  .topbar .top a{min-height:44px;padding:0 5px;font-size:12.5px}
  .topbar .top a:first-child{padding-left:0}
  .topbar .top a:last-child{padding-right:0}
  .home-hero{gap:20px}
  .home-hero .mast.compact{gap:8px}
  .home-hero .mast.compact .logo{max-width:250px}
  .home-hero .mast.compact .hello{font-size:14px}
  .home-hero .need{gap:10px}
  .home-hero .choices a{padding:12px 14px;min-height:58px}
  .home-hero .how3{grid-template-columns:1fr;gap:8px;padding:12px 14px;background:var(--raised);border:1px solid var(--line)}
  .home-hero .how3 li{font-size:12px;gap:10px}
  .home-hero .how3 b{width:22px;height:22px}
  .thumbs{grid-template-columns:repeat(2,1fr);gap:10px}
  .approved{grid-template-columns:1fr}
  .subnav{gap:6px}
  .subnav a{padding:8px 11px;font-size:13px;min-height:40px}
  .jump{gap:6px}
  .jump a{padding:0 10px;font-size:12.5px;min-height:36px}
  .tools .item{position:relative;padding:14px 26px 14px 12px}
  .tools .item:last-child:nth-child(odd){grid-column:1/-1;min-height:auto}
  .tools .item::after{content:"\\2192";position:absolute;right:10px;bottom:10px;font:500 14px/1 var(--mono);color:var(--muted)}
  .more .act{align-self:stretch;text-align:center}
  .acts .act.buy{flex:1;text-align:center}
  footer{flex-direction:column;gap:6px}
}
/* ---------- tools page: four plain cards, one line and one button each */
.toolbox{display:grid;grid-template-columns:1fr;gap:12px}
.tool{display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:20px;background:var(--raised);border:1px solid var(--line);text-decoration:none;color:var(--paper);transition:border-color 150ms var(--ease)}
.tool h2{font:900 24px/1.05 var(--display);letter-spacing:.06em;text-transform:uppercase;margin:0}
.tool p{margin:0;font-size:14px;line-height:1.5;color:var(--muted);max-width:46ch}
.tool .act{margin-top:auto}
.tool:hover{border-color:var(--paper)}
.tool:hover .act{border-color:var(--paper)}
.tool:focus-visible{outline:2px solid var(--yellow);outline-offset:3px}
@media (min-width:641px){.toolbox{grid-template-columns:1fr 1fr;gap:16px}.tool{padding:24px;min-height:180px}.tool h2{font-size:28px}.tool p{font-size:15px}}
@media (max-width:640px){.tool{padding:16px;gap:8px}.tool h2{font-size:21px}.tool p{font-size:13px}.tool .act{align-self:stretch;text-align:center}}
/* ---------- ATAK watch library (atak-watches.html) */
.wl-back{display:inline-flex;align-items:center;gap:6px;font:500 13px/1 var(--mono);color:var(--coyote);text-decoration:none;align-self:flex-start;padding:6px 0}
.wl-back:hover{color:var(--paper)}
.wl-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.wl-filters{display:flex;flex-wrap:wrap;gap:8px}
.wl-filters button{min-height:40px;padding:8px 12px;border:1px solid var(--line);background:var(--raised);color:var(--paper);font:500 13px/1 var(--mono);cursor:pointer;transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.wl-filters button:hover{border-color:var(--muted)}
.wl-filters button[aria-pressed=true]{background:var(--paper);color:var(--bg);border-color:var(--paper);font-weight:700}
.wl-count{font:500 13px/1 var(--mono);color:var(--muted);margin:0;font-variant-numeric:tabular-nums}
.wl-deck{background:var(--raised);border:1px solid var(--line);display:flex;flex-direction:column}
.wl-deck-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:12px 20px;border-bottom:1px dashed var(--line);font:600 12px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--coyote)}
.wl-deck-nav{display:flex;align-items:center;gap:8px}
.wl-pos{color:var(--muted);font-variant-numeric:tabular-nums;min-width:48px;text-align:center}
.wl-navbtn{min-width:44px;min-height:40px;padding:0 12px;border:1px solid var(--line);background:var(--bg);color:var(--paper);font:600 14px/1 var(--mono);cursor:pointer;transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.wl-navbtn:hover:not([disabled]){border-color:var(--yellow);color:var(--yellow)}
.wl-navbtn[disabled]{opacity:.35;cursor:default}
.wl-deck-body{display:grid;grid-template-columns:1fr;gap:20px;padding:20px}
.wl-visual{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:18px;background:var(--bg);border:1px solid var(--line)}
.wl-svg{width:176px;height:176px}
.wl-svg svg{width:100%;height:100%;display:block}
.wl-hint{margin:0;font:500 11px/1.3 var(--mono);color:var(--muted);text-align:center}
.wl-main{display:flex;flex-direction:column;gap:14px;min-width:0}
.wl-headrow{display:flex;flex-direction:column;gap:8px}
.wl-title{font:900 32px/1 var(--display);letter-spacing:.06em;text-transform:uppercase;margin:0;color:var(--paper)}
.wl-pricebar{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px 14px;padding:12px 14px;background:var(--bg);border:1px solid var(--line);border-left:3px solid var(--yellow)}
.wl-price{font:700 20px/1.1 var(--mono);color:var(--paper);font-variant-numeric:tabular-nums}
.wl-fee{font:500 12px/1.3 var(--mono);color:var(--coyote)}
.wl-batt{display:flex;flex-direction:column;gap:6px}
.wl-batt-row{display:flex;justify-content:space-between;gap:8px;font:500 12px/1.2 var(--mono);color:var(--muted)}
.wl-batt-row b{color:var(--paper);font-weight:700}
.wl-batt-track{height:8px;background:var(--bg);border:1px solid var(--line)}
.wl-batt-fill{height:100%;background:var(--yellow);transition:width 220ms var(--ease)}
.wl-specs{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:0}
.wl-spec{background:var(--bg);border:1px solid var(--line);padding:8px 10px}
.wl-spec dt{font:500 11px/1.2 var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.wl-spec dd{margin:4px 0 0;font:700 13px/1.3 var(--mono);color:var(--paper)}
.wl-sub{font:600 12px/1.2 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--coyote);margin:2px 0 0}
.wl-features{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:5px;font-size:13.5px;line-height:1.45;color:var(--paper)}
.wl-why{margin:0;font-size:14px;line-height:1.55;color:var(--paper)}
.wl-caveat{margin:0;padding:10px 12px;border-left:3px solid var(--coyote);background:var(--bg);font-size:13px;color:var(--muted)}
.wl-acts{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding-top:4px}
.wl-copy-status{font:500 12px/1 var(--mono);color:var(--coyote)}
.wl-shelf{display:grid;grid-template-columns:1fr;gap:10px;margin-top:14px}
.wl-item{text-align:left;background:var(--raised);border:1px solid var(--line);padding:14px 16px;display:flex;flex-direction:column;gap:6px;cursor:pointer;color:var(--paper);font-family:var(--mono);transition:border-color 150ms var(--ease),transform 150ms var(--ease)}
.wl-item:hover{border-color:var(--muted);transform:translateY(-1px)}
.wl-item.is-active{border-color:var(--yellow);box-shadow:inset 3px 0 0 var(--yellow)}
.wl-item-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:11px;letter-spacing:.08em;text-transform:uppercase}
.wl-item-code{color:var(--coyote)}
.wl-item-badge{color:var(--yellow);font-weight:700}
.wl-item-name{font:900 20px/1.05 var(--display);letter-spacing:.05em;text-transform:uppercase;color:var(--paper)}
.wl-item-meta{font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}
.wl-notes{display:grid;grid-template-columns:1fr;gap:12px}
.wl-box{background:var(--raised);border:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:10px}
.wl-box h3{font:900 22px/1.05 var(--display);letter-spacing:.06em;text-transform:uppercase;margin:0}
.wl-box p{margin:0;font-size:13.5px;line-height:1.55;color:var(--muted)}
.wl-box b{color:var(--paper)}
.wl-box.warn{border-color:var(--red)}
.wl-box.warn h3{color:var(--red-text)}
@media (min-width:641px){
  .wl-specs{grid-template-columns:repeat(3,1fr)}
  .wl-shelf{grid-template-columns:repeat(2,1fr);gap:12px}
  .wl-notes{grid-template-columns:1fr 1fr;gap:16px}
}
@media (min-width:860px){
  .wl-deck-body{grid-template-columns:240px minmax(0,1fr);gap:28px;padding:24px;align-items:start}
  .wl-title{font-size:38px}
  .wl-shelf{grid-template-columns:repeat(3,1fr);gap:12px}
}
@media (max-width:640px){
  .wl-deck-head{padding:10px 14px;gap:8px}
  .wl-navbtn{padding:0 10px;min-width:40px;font-size:13px}
  .wl-deck-body{padding:14px;gap:16px}
  .wl-title{font-size:26px}
  .wl-pricebar{flex-direction:column;gap:4px}
  .wl-batt-row{flex-wrap:wrap}
  .wl-specs{grid-template-columns:1fr 1fr}
  .wl-acts .act{flex:1;text-align:center}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}

/* ==========================================================================
   ELEVATED WORKSHOP / KIT-TAG OVERHAUL
   - Inter for clean, scannable prose & labels
   - IBM Plex Mono reserved for specs, part codes, prices, measurements & tags
   - FP Stencil for bold workshop headings
   ========================================================================== */
:root{
  --bg:#171A18; --raised:#202421; --raised-2:#282D29; --line:#333934; --line-hi:#4E5650; --grid:#1E221F;
  --paper:#F0ECE1; --muted:#ABA89D; --coyote:#C2AA7E; --olive:#5A6332;
  --yellow:#F4C21B; --yellow-hi:#FAD046; --ink-on-yellow:#171A18;
  --sans:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
}
body{font:400 15.5px/1.6 var(--sans);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
p,.body,.intro,.hint,.note,.privacy,.rule,.fits,.al-summary,.al-notes,.tool p,.wl-why,.wl-features,.wl-box p{font-family:var(--sans)}
.label,.k,.pass,.badge,.spec,.meta,.code,.price,.ticket-head,.steps li::before,.how3 b,.proj-n,.al-count,.al-spec,.spec-table,.est-line dd,.est-total b,.stat b,.co-total b{font-family:var(--mono)}
.label{font-size:12px;letter-spacing:.1em;text-transform:uppercase;font-weight:600}
h1,h2,h3{letter-spacing:.05em}
.head{gap:10px}
.head .intro{font-size:16px;line-height:1.55;color:var(--muted);max-width:60ch}
input[type=text],input[type=email],input[type=number],input[type=url],input[type=password],textarea,select{
  font-family:var(--sans);font-size:15px;border-color:var(--line);background-color:var(--bg)}
input[type=number],#code-in{font-family:var(--mono)}
.field>label,.field>.legend{font:600 14px/1.35 var(--sans);color:var(--paper)}
.chip>span{font-family:var(--sans);font-size:14px;font-weight:500}
.check{font-family:var(--sans)}
.act{font:600 13.5px/1.2 var(--sans);padding:10px 15px;transition:border-color 150ms var(--ease),background-color 150ms var(--ease),transform 120ms var(--ease)}
.act.buy{background:var(--yellow);color:var(--ink-on-yellow);border-color:var(--yellow);font-weight:700}
.act.buy:hover{background:var(--yellow-hi);border-color:var(--yellow-hi)}
.more{background:var(--raised);border:1px solid var(--line);border-left:3px solid var(--coyote)}
.more p{font-size:15px;color:var(--paper)}

/* streamlined top bar */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:16px;border-bottom:1px solid var(--line);padding-block:4px 10px;margin-bottom:0}
.topbar-right{display:flex;align-items:center;gap:12px;min-width:0}
.top-brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none;flex:none;min-height:44px}
.top-brand span{font:900 22px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;color:var(--paper)}
.top-mark{width:32px;height:32px;display:block;flex:none}
.topbar .top{display:flex;align-items:center;gap:4px;border-bottom:0;margin-bottom:0}
.topbar .top a{font:500 14px/1 var(--sans);color:var(--muted);padding:0 12px;min-height:42px}
.topbar .top a:hover,.topbar .top a[aria-current=page]{color:var(--paper)}
.top-cta{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 18px 0 22px;background:var(--yellow);color:var(--ink-on-yellow);
  font:900 17px/1 var(--display);letter-spacing:.07em;text-transform:uppercase;text-decoration:none;flex:none;
  clip-path:polygon(10px 0,100% 0,100% 100%,10px 100%,0 calc(100% - 10px),0 10px);
  transition:background-color 150ms var(--ease),transform 120ms var(--ease)}
.top-cta:hover{background:var(--yellow-hi);transform:translateY(-1px)}

/* structured workshop footer */
.site-foot{display:grid;grid-template-columns:1.3fr repeat(3,1fr);gap:28px 24px;border-top:1px solid var(--line);padding-top:32px;font-size:13.5px;color:var(--muted)}
.sf-brand{display:flex;flex-direction:column;gap:8px}
.sf-brand .top-brand{min-height:auto;padding:0}
.sf-brand p{margin:0;font-size:13px;color:var(--muted);max-width:30ch}
.sf-copy{font:500 11.5px/1.4 var(--mono);color:var(--faint);margin-top:4px}
.sf-col{display:flex;flex-direction:column;gap:8px}
.sf-col b{font:600 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--coyote);margin-bottom:2px}
.sf-col a{text-decoration:none;color:var(--muted);font-size:13.5px;line-height:1.4;transition:color 150ms var(--ease)}
.sf-col a:hover{color:var(--paper)}

/* homepage: editorial workbench hero + photo mosaic + 3 clear paths */
.hero{display:grid;grid-template-columns:1fr;gap:28px;align-items:center}
.hero-copy{display:flex;flex-direction:column;align-items:flex-start;gap:14px}
.hero-copy .logo{width:100%;max-width:360px;height:auto;display:block}
.hero-copy h1{font-size:40px;line-height:1;margin:4px 0 0;color:var(--paper)}
.hero-lead{margin:0;font-size:16px;line-height:1.55;color:var(--muted);max-width:46ch}
.hero-acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:4px;width:100%}
.hero-acts .btn{font-size:20px;padding:15px 24px 15px 30px;text-decoration:none;display:inline-flex;align-items:center;gap:8px}
.btn-sec{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:50px;padding:0 20px;border:1px solid var(--line-hi);background:var(--raised);color:var(--paper);
  font:600 14.5px/1 var(--sans);text-decoration:none;transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.btn-sec:hover{border-color:var(--paper);background:var(--raised-2)}
.hero-meta{margin:4px 0 0;font:500 12px/1.5 var(--mono);color:var(--coyote);letter-spacing:.04em}

.hero-mosaic{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.hm-card{position:relative;display:block;overflow:hidden;border:1px solid var(--line);background:var(--raised);aspect-ratio:4/3;text-decoration:none;transition:border-color 150ms var(--ease)}
.hm-card.hm-big{grid-column:1/-1;aspect-ratio:16/10}
.hm-card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:transform 320ms var(--ease)}
.hm-card:hover{border-color:var(--paper)}
.hm-card:hover img{transform:scale(1.03)}
.hm-tag{position:absolute;left:0;bottom:0;background:rgba(23,26,24,.9);color:var(--paper);font:600 11px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;
  padding:7px 12px 7px 10px;clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,0 100%)}
.hm-card.hm-big .hm-tag{background:var(--yellow);color:var(--ink-on-yellow)}

.paths-sec{display:flex;flex-direction:column;gap:16px}
.paths{display:grid;grid-template-columns:1fr;gap:12px}
.path-card{display:flex;flex-direction:column;gap:10px;padding:22px;background:var(--raised);border:1px solid var(--line);text-decoration:none;color:var(--paper);
  transition:border-color 150ms var(--ease),transform 150ms var(--ease),background-color 150ms var(--ease)}
.path-card:hover{border-color:var(--paper);background:var(--raised-2);transform:translateY(-2px)}
.path-card.is-primary{border-color:rgba(244,194,27,.55);background:linear-gradient(180deg,rgba(244,194,27,.07),var(--raised) 55%)}
.path-card.is-primary:hover{border-color:var(--yellow)}
.path-num{font:700 12px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--coyote)}
.path-card.is-primary .path-num{color:var(--yellow)}
.path-card h3{font:900 26px/1 var(--display);letter-spacing:.05em;text-transform:uppercase;margin:0}
.path-card p{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
.path-go{margin-top:auto;padding-top:6px;font:600 13.5px/1 var(--sans);color:var(--paper);display:inline-flex;align-items:center;gap:6px}
.path-card.is-primary .path-go{color:var(--yellow)}

.how-band{display:grid;grid-template-columns:1fr;gap:12px;list-style:none;margin:0;padding:18px 20px;background:var(--raised);border:1px solid var(--line);border-left:3px solid var(--yellow)}
.how-band li{display:grid;grid-template-columns:34px 1fr;gap:12px;align-items:start}
.how-band b{font:700 13px/1 var(--mono);color:var(--yellow);display:grid;place-items:center;width:30px;height:30px;border:1px solid rgba(244,194,27,.45)}
.how-band strong{display:block;font:600 14.5px/1.3 var(--sans);color:var(--paper)}
.how-band span{display:block;font-size:13.5px;line-height:1.45;color:var(--muted);margin-top:2px}

.work-strip{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.ws-card{display:flex;flex-direction:column;gap:8px;text-decoration:none;color:var(--paper)}
.ws-pic{position:relative;display:block;aspect-ratio:1/1;border:1px solid var(--line);background:var(--raised);overflow:hidden;transition:border-color 150ms var(--ease)}
.ws-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:transform 300ms var(--ease)}
.ws-card:hover .ws-pic{border-color:var(--paper)}
.ws-card:hover .ws-pic img{transform:scale(1.04)}
.ws-card span.ws-t{font:500 13.5px/1.35 var(--sans);color:var(--muted)}
.ws-card:hover span.ws-t{color:var(--paper)}

.extras-band{display:grid;grid-template-columns:1fr;gap:12px}
h2 + .extras-band{margin-top:16px}
/* homepage photo slots with no photo yet */
.ph-slot{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:12px 12px 30px;text-align:center;border:1px dashed var(--coyote);
  background:repeating-linear-gradient(135deg,transparent 0 12px,rgba(179,155,112,.07) 12px 24px)}
.ph-slot b{font:600 11px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--yellow)}
.ph-slot span{font:400 13px/1.35 var(--sans);color:var(--muted);max-width:22ch}
.extra-card{display:flex;flex-direction:column;gap:8px;padding:20px 22px;background:var(--raised);border:1px solid var(--line);text-decoration:none;color:var(--paper);transition:border-color 150ms var(--ease),background-color 150ms var(--ease)}
.extra-card:hover{border-color:var(--paper);background:var(--raised-2)}
.extra-card h3{font:900 24px/1 var(--display);letter-spacing:.05em;text-transform:uppercase;margin:2px 0 0}
.extra-card p{margin:0;font-size:14px;line-height:1.5;color:var(--muted);max-width:48ch}
.extra-card .path-go{margin-top:4px;font-size:13.5px}

/* shop: intentional technical spec-plate header for items awaiting photos */
.spec-plate{margin:-20px -20px 4px;aspect-ratio:16/9;background:var(--bg);
  background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:20px 20px;
  border-bottom:1px solid var(--line);padding:14px 16px;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden}
.spec-plate::before{content:"";position:absolute;top:0;right:0;width:28px;height:28px;background:linear-gradient(225deg,var(--yellow) 50%,transparent 50%);opacity:.85}
.sp-top,.sp-bot{display:flex;justify-content:space-between;align-items:center;gap:8px;font:600 11px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.sp-code{color:var(--coyote)}
.sp-mid{display:flex;flex-direction:column;gap:4px;padding:6px 0}
.sp-mid strong{font:900 32px/1 var(--display);letter-spacing:.06em;color:var(--paper)}
.sp-mid span{font:500 12.5px/1.35 var(--mono);color:var(--muted)}
.sp-bot{border-top:1px dashed var(--line);padding-top:10px;font-size:10.5px}
.approved .item{padding:20px;gap:12px}
#approved .approved{align-items:stretch}
.reorder-box{background:var(--raised);border:1px solid var(--line);padding:24px;max-width:740px}
.reorder-box h2{margin-top:6px}

/* custom & quote: guided 3-path mode switcher + collapsible ballpark drawer */
.flow-root{display:flex;flex-direction:column;gap:32px}
.flow-tabs{display:grid;grid-template-columns:1fr;gap:10px}
.flow-btn{text-align:left;display:flex;flex-direction:column;gap:6px;padding:16px 18px;background:var(--raised);border:1px solid var(--line);color:var(--paper);cursor:pointer;
  transition:border-color 150ms var(--ease),background-color 150ms var(--ease),transform 120ms var(--ease)}
.flow-btn:hover{border-color:var(--line-hi);background:var(--raised-2)}
.flow-btn[aria-pressed=true]{border-color:var(--yellow);background:linear-gradient(180deg,rgba(244,194,27,.1),var(--raised) 70%);box-shadow:inset 3px 0 0 var(--yellow)}
.flow-btn .fb-k{font:600 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--coyote)}
.flow-btn[aria-pressed=true] .fb-k{color:var(--yellow)}
.flow-btn .fb-t{font:900 22px/1.05 var(--display);letter-spacing:.05em;text-transform:uppercase}
.flow-btn .fb-d{font:400 13.5px/1.4 var(--sans);color:var(--muted)}
#flow-root[data-flow=custom] label.chip:has(#cat-comms),#flow-root[data-flow=custom] label.chip:has(#cat-print){display:none}

.est-drawer{background:var(--raised);border:1px solid var(--line)}
.est-drawer>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:16px 20px;user-select:none}
.est-drawer>summary::-webkit-details-marker{display:none}
.est-drawer>summary:hover{background:var(--raised-2)}
.est-sum-copy{display:flex;flex-direction:column;gap:3px}
.est-sum-copy b{font:900 22px/1.05 var(--display);letter-spacing:.05em;text-transform:uppercase;color:var(--paper)}
.est-sum-copy span{font:400 13.5px/1.4 var(--sans);color:var(--muted)}
.est-pill{flex:none;font:600 12px/1 var(--mono);letter-spacing:.06em;text-transform:uppercase;padding:9px 14px;border:1px solid var(--line-hi);color:var(--paper);background:var(--bg)}
.est-drawer[open]>summary{border-bottom:1px dashed var(--line)}
.est-drawer[open] .est-pill{border-color:var(--yellow);color:var(--yellow)}
.est-drawer .ticket{margin-top:0;border:0}
.est-drawer .ticket-head{display:none}
.aside-list{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-direction:column;gap:10px;font-size:13.5px;color:var(--muted)}
.aside-list li{display:flex;gap:10px;align-items:flex-start}
.aside-list svg{width:28px;height:28px;flex:none;margin-top:1px}
.aside-list strong{color:var(--paper);font-weight:600;display:block}

/* desktop overrides (>= 860px) */
@media (min-width:860px){
  .topbar{padding-block:6px 14px}
  .topbar .top a{padding:0 14px;font-size:14.5px}
  .hero{grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr);gap:48px;align-items:center;padding-top:8px}
  .hero-copy .logo{max-width:400px}
  .hero-copy h1{font-size:48px}
  .hero-lead{font-size:16.5px}
  .hero-acts{width:auto}
  .hero-mosaic{grid-template-columns:1.15fr .85fr;grid-template-rows:1fr 1fr;gap:12px}
  .hm-card.hm-big{grid-column:1;grid-row:1/span 2;aspect-ratio:auto;min-height:360px}
  .hm-card{aspect-ratio:4/3}
  .paths{grid-template-columns:repeat(3,1fr);gap:16px}
  .paths-4{grid-template-columns:repeat(4,1fr)}
  .paths-4 .path-card{padding:20px}
  .path-card{padding:24px;min-height:220px}
  .how-band{grid-template-columns:repeat(3,1fr);gap:24px;padding:22px 24px}
  .work-strip{grid-template-columns:repeat(4,1fr);gap:16px}
  .extras-band{grid-template-columns:1fr 1fr;gap:16px}
  .flow-tabs{grid-template-columns:repeat(3,1fr);gap:14px}
  .flow-btn{padding:18px 20px}
  #comms .approved{grid-template-columns:repeat(3,1fr);align-items:stretch}
  .steps.steps-5{grid-template-columns:repeat(5,1fr);gap:12px}
  .steps.steps-5 li{display:flex;flex-direction:column;gap:8px;padding:16px;background:var(--raised);border:1px solid var(--line);font-size:13.5px}
}

/* mobile overrides (<= 640px) */
@media (max-width:640px){
  .topbar{padding-block:6px 0;gap:0}
  .topbar-right{width:100%}
  .top-cta{display:none}
  .is-home .top-brand{display:inline-flex}
  .top-brand{min-height:36px;padding:6px 0 4px}
  .top-mark{width:24px;height:24px}
  .top-brand span{font-size:18px}
  .topbar .top{width:100%;justify-content:space-between;gap:0}
  .topbar .top a{font-size:13px;padding:0 4px;min-height:42px}
  .hero{gap:22px}
  .hero-copy .logo{max-width:240px}
  .hero-copy h1{font-size:34px}
  .hero-lead{font-size:15px}
  .hero-acts{flex-direction:column}
  .hero-acts .btn,.hero-acts .btn-sec{width:100%;justify-content:center;text-align:center}
  .hero-mosaic{gap:8px}
  .hm-card.hm-big{aspect-ratio:16/10}
  .path-card{padding:18px}
  .path-card h3{font-size:23px}
  .reorder-box{padding:18px}
  .est-drawer>summary{padding:14px 16px;flex-wrap:wrap;gap:10px}
  .est-sum-copy b{font-size:19px}
  .site-foot{grid-template-columns:1fr 1fr;gap:22px 16px;padding-top:24px}
  .sf-brand{grid-column:1/-1}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
"""

# Drawer baseplates (Gridfinity) and 10-inch rack faceplates are switched off for now (Josh, 29 Nov 2026).
# Their pages, prices and js/measure.js are all still here: set this to True and rebuild to bring them back.
SHOW_MADE_TO_MEASURE = False
MEASURE_PAGES = ("drawer-baseplates.html", "rack-faceplates.html", "fit-slice.html")


def nav(current):
    pages = [("request.html", "Custom prints"), ("minis.html", "Minis"), ("jobs.html", "Recent work"), ("shop.html", "Airsoft shop")]
    here = "request.html" if current == "atak-watches.html" else current
    links = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == here else "", t) for h, t in pages)
    mark = MARK.replace('<svg ', '<svg class="top-mark" ', 1)
    brand = '<a class="top-brand" href="index.html" aria-label="Field Printed home">%s<span>Field Printed</span></a>' % mark
    cta = '<a class="top-cta" href="request.html#request">Get a quote</a>'
    return '  <div class="topbar">%s<div class="topbar-right"><nav class="top" aria-label="Pages">%s</nav>%s</div></div>\n' % (brand, links, cta)


FOOTER = """  <footer class="site-foot">
    <div class="sf-brand">
      <a class="top-brand" href="index.html" aria-label="Field Printed home">__MARK_FOOT__<span>Field Printed</span></a>
      <p>Useful prints. No tat. Replacement parts, home fixes, minis and airsoft kit, printed to order in the UK.</p>
      <span class="sf-copy">&#169; 2026 Field Printed &#183; UK postage</span>
    </div>
    <div class="sf-col">
      <b>Pages</b>
      <a href="request.html">Custom prints</a>
      <a href="minis.html">Resin miniatures</a>
      <a href="jobs.html">Recent work</a>
      <a href="shop.html">Airsoft shop</a>
    </div>
    <div class="sf-col">
      <b>Tools &amp; Specs</b>
      <a href="tools.html">All tools</a>
      <a href="request.html#estimate">Rough price calculator</a>
      <a href="fit-slice.html">Fit-slice first</a>
      <a href="shop.html#reorder">Reorder by part code</a>
      <a href="shop.html#specs">Tolerances &amp; materials</a>
      <a href="atak-watches.html">ATAK watch library</a>
    </div>
    <div class="sf-col">
      <b>Elsewhere</b>
      <a class="link-x" href="https://www.youtube.com/@FieldPrinted" data-name="YouTube">YouTube &#8599;</a>
      <a class="link-x" href="https://www.ebay.co.uk/usr/fieldprinted" data-name="eBay">eBay &#8599;</a>
      <a class="link-x" href="https://makerworld.com/en/@bfjim" data-name="MakerWorld">MakerWorld &#8599;</a>
    </div>
  </footer>
"""

LIGHTBOX = """
  <dialog id="lightbox" aria-label="Photo viewer">
    <img id="lb-img" alt="">
    <div class="lb-bar">
      <button type="button" id="lb-prev" aria-label="Previous photo">&#8249;</button>
      <span id="lb-count" aria-live="polite"></span>
      <button type="button" id="lb-next" aria-label="Next photo">&#8250;</button>
      <button type="button" id="lb-close">Close</button>
    </div>
  </dialog>
"""

# KIT FOR SALE data, shared by the shop page and the order form
DATA = """  <!-- APPROVED KIT: add one { } block per print that PASSED, separated by commas.
       name      what it is
       category  Airsoft, Tabletop, Repair part or Something else (fills the order form)
       spec      the Spec Tag numbers, e.g. "1h42 · 38 g · held 6.4 kg"
       price     e.g. "£12", or "" if it's file-only
       video     link to the YouTube test
       file      link to the MakerWorld/Printables file, or ""
       canSell   true only if it's your own design, or the designer's licence allows selling prints
       badge     tag on the card, e.g. "NEW" (default "PASSED")
       fits      which replicas it fits
       credit    designer credit, e.g. "Designed by Mr. Fixit"
       photos    [{"src":"img/name.jpg","alt":"what it shows"}], files go in the img folder
       options   material choices, e.g. [{"label":"PETG","price":"£30"},{"label":"Carbon-fibre PETG","price":"£35"}]
       code      part code, FP-<AIR|TAB|LAB|REP|PRO>-<4 digits>-R<revision>, e.g. "FP-AIR-0001-R1".
                 Bump the R number whenever the part's size or shape changes. Put it on the bag label too.
       Airsoft items ask the buyer to tick "I'm 18 or over" before they can order.
       Example (delete the // to use it):
       // {"name":"M4 hard mag pouch","category":"Airsoft","spec":"1h12 · 41 g · held 6.4 kg","price":"£9","video":"https://youtu.be/...","file":"https://makerworld.com/...","canSell":false}
  -->
  <script type="application/json" id="approved-data">
  [
    {"name":"M249 hand rail","category":"Airsoft","badge":"NEW","photos":[{"src":"img/m249-bench.jpg","alt":"Printed rail fitted to an airsoft M249 on the workbench"},{"src":"img/m249-hand.jpg","alt":"Close-up of the printed rail and grip panels"},{"src":"img/m249-wall.jpg","alt":"Side view of the M249 with the printed rail fitted"}],"spec":"Rail and locking clip","fits":"Fits airsoft M249 replicas","credit":"Designed by Mr. Fixit","price":"£30","options":[{"label":"Standard PETG","price":"£30"},{"label":"Carbon-fibre PETG, black or grey","price":"£35","cf":true}],"video":"","file":"","canSell":true,"code":"FP-AIR-0001-R1"},
    {"name":"HK21 rail","category":"Airsoft","badge":"NEW","spec":"Full-length handguard rail · 345 mm","fits":"Fits airsoft HK21 replicas","credit":"Designed by Mr. Fixit","price":"£40","options":[{"label":"Standard PETG","price":"£40"},{"label":"Carbon-fibre PETG, black or grey","price":"£45","cf":true}],"video":"","file":"","canSell":true,"code":"FP-AIR-0002-R1"},
    {"name":"Revolver outer barrel","category":"Airsoft","badge":"NEW","spec":"138 mm","fits":"Fits airsoft gas revolvers. Tell me your model when you order","credit":"Designed by Mr. Fixit","price":"£10","options":[{"label":"Standard PETG","price":"£10"},{"label":"Carbon-fibre PETG, black or grey","price":"£15","cf":true}],"video":"","file":"","canSell":true,"code":"FP-AIR-0003-R1"}
  ]
  </script>
"""

# Homepage photo slots. Drop a photo with this name into photos/ and rebuild: it replaces the
# "Photo needed" box. Until then the box says what to shoot.
def photo_slot(fname, alt, need):
    if os.path.isfile(os.path.join(HERE, "..", "photos", fname)):
        return '<img src="img/%s" alt="%s" loading="lazy">' % (fname, html.escape(alt, quote=True))
    return '<span class="ph-slot"><b>Photo needed</b><span>%s</span></span>' % html.escape(need)


HOME = """
  <section class="hero" aria-labelledby="hero-h">
    <div class="hero-copy">
      __LOGO__
      <h1 id="hero-h">Useful prints. No tat.</h1>
      <p class="hero-lead">3D printing, made to order in the UK. Replacement parts, household fixes, organisers, minis, or a model you found online. Send a photo, link or STL and I'll reply with a price.</p>
      <div class="hero-acts">
        <a class="btn" href="request.html">Get a quote &#8594;</a>
        <a class="btn-sec" href="request.html#estimate">Rough price first</a>
      </div>
      <p class="hero-meta">PETG &#183; Carbon-fibre PETG &#183; Resin &#183; Posted across the UK</p>
    </div>
    <div class="hero-mosaic" aria-label="Recent prints">
      <a class="hm-card hm-big" href="jobs.html#album-wargaming-terrain">
        <img src="img/work-terrain.jpg" alt="Printed tabletop terrain: ruined buildings, a tower and a graveyard">
        <span class="hm-tag">Tabletop terrain</span>
      </a>
      <a class="hm-card" href="request.html#request">
        __SLOT_REPAIR__
        <span class="hm-tag">Replacement parts</span>
      </a>
      <a class="hm-card" href="jobs.html#album-meshtastic-hub">
        <img src="img/work-hub.jpg" alt="Meshtastic hub in a white printed box" style="object-position:50% 92%">
        <span class="hm-tag">Printed cases</span>
      </a>
    </div>
  </section>

  <section class="paths-sec" aria-labelledby="need-h">
    <div>
      <p class="label">Four ways to start</p>
      <h2 id="need-h">What do you need?</h2>
    </div>
    <nav class="paths paths-4" aria-label="What do you need?">
      <a class="path-card is-primary" href="request.html#request">
        <span class="path-num">01 &#183; Something broke</span>
        <h3>Replace a part</h3>
        <p>Snapped clip, lost knob or a bracket nobody sells any more. Send a photo of it next to a ruler.</p>
        <span class="path-go">Send a photo &#8594;</span>
      </a>
      <a class="path-card" href="request.html#ask-print">
        <span class="path-num">02 &#183; Found a file</span>
        <h3>Print a model</h3>
        <p>Paste a MakerWorld, Cults3D or Printables link, or send your own STL file.</p>
        <span class="path-go">Send a link or STL &#8594;</span>
      </a>
      <a class="path-card" href="request.html#ask-made">
        <span class="path-num">03 &#183; Made to fit</span>
        <h3>Design something new</h3>
        <p>Organisers, holders, mounts and cases, drawn up to fit your space or your kit.</p>
        <span class="path-go">Describe the job &#8594;</span>
      </a>
      <a class="path-card" href="minis.html">
        <span class="path-num">04 &#183; Tabletop</span>
        <h3>Minis and terrain</h3>
        <p>Fine-detail resin figures in 28 mm and 32 mm, plus bits, bases and scenery.</p>
        <span class="path-go">See resin printing &#8594;</span>
      </a>
    </nav>
  </section>

  <ol class="how-band" aria-label="How it works">
    <li><b>01</b><div><strong>Tell me what you need</strong><span>Send photos and rough sizes, a link to a model, or an STL file.</span></div></li>
    <li><b>02</b><div><strong>Clear price before you pay</strong><span>I check the job and email you a firm price. Nothing to pay until you say yes.</span></div></li>
    <li><b>03</b><div><strong>Printed, checked, posted</strong><span>Printed in dried filament or resin, checked, and posted across the UK.</span></div></li>
  </ol>

  <section class="proof" aria-labelledby="proof-h">
    <div class="proof-head">
      <div><p class="label">Off the printer</p><h2 id="proof-h">Recent work</h2></div>
      <a class="act" href="jobs.html">All __JOB_COUNT__ jobs &#8594;</a>
    </div>
    <div class="work-strip">
      <a class="ws-card" href="request.html#request"><span class="ws-pic">__SLOT_FIX__</span><span class="ws-t">Household fix</span></a>
      <a class="ws-card" href="request.html#ask-made"><span class="ws-pic">__SLOT_ORGANISER__</span><span class="ws-t">Organiser or holder</span></a>
      <a class="ws-card" href="jobs.html#album-meshtastic-node"><span class="ws-pic"><img src="img/work-node.jpg" alt="Meshtastic node in a tan printed case" loading="lazy"></span><span class="ws-t">Meshtastic node case</span></a>
      <a class="ws-card" href="jobs.html#album-wargaming-terrain"><span class="ws-pic"><img src="img/work-terrain.jpg" alt="Printed tabletop wargaming terrain" loading="lazy"></span><span class="ws-t">Tabletop wargaming terrain</span></a>
    </div>
  </section>

  <section aria-labelledby="spec-h">
    <p class="label">Also from the bench</p>
    <h2 id="spec-h">Airsoft and comms</h2>
    <div class="extras-band">
      <a class="extra-card" href="shop.html">
        <span class="label">Airsoft &#183; 18+</span>
        <h3>Airsoft kit</h3>
        <p>Ready-made rails and parts for airsoft replicas, in PETG or carbon-fibre PETG. UK postage included, order and pay in one go.</p>
        <span class="path-go">Airsoft shop &#8594;</span>
      </a>
      <a class="extra-card" href="request.html#comms">
        <span class="label">Comms and mapping</span>
        <h3>Meshtastic nodes, ATAK &amp; watches</h3>
        <p>Pre-flashed UK 868 MHz nodes in printed cases, ATAK team config packs, and approved Wear OS marshal watches.</p>
        <span class="path-go">See comms and mapping &#8594;</span>
      </a>
    </div>
  </section>
"""
for _k, _v in {
        "__SLOT_REPAIR__": photo_slot("general-repair.jpg", "Printed replacement part next to the broken original", "Broken part next to its printed replacement"),
        "__SLOT_FIX__": photo_slot("general-fix.jpg", "Printed household part fitted and in use", "A printed fix fitted at home"),
        "__SLOT_ORGANISER__": photo_slot("general-organiser.jpg", "Printed organiser in use", "An organiser or holder in use")}.items():
    HOME = HOME.replace(_k, _v)

CHECKOUT = """
  <div class="paybar" id="paybar" hidden role="region" aria-label="Your order">
    <span>Your order's in.</span><a class="act buy" id="paybar-link" href="https://paypal.me/JoshJamesff" target="_blank" rel="noopener">Pay with PayPal</a>
    <button type="button" class="paybar-x" id="paybar-x" aria-label="Hide this">&#215;</button>
  </div>
  <!-- CHECKOUT: opens from "Order and pay". It posts to the Netlify form part-request
       (the form itself lives on request.html), so orders arrive exactly as before. -->
  <dialog id="checkout" class="sheet" aria-labelledby="co-title">
    <form id="co-form" novalidate>
      <div class="sheet-head">
        <p class="label">Order and pay</p>
        <button type="button" class="al-close" id="co-close" aria-label="Close order">Close</button>
      </div>
      <div class="sheet-body" id="co-body">
        <div class="co-sum" id="co-summary"></div>
        <p class="hp"><label>Leave this empty <input id="co-bot" tabindex="-1" autocomplete="off"></label></p>
        <fieldset class="field" id="co-opts-wrap">
          <legend class="legend">Material</legend>
          <div class="chips" id="co-opts"></div>
        </fieldset>
        <div class="field" id="co-colour-cf-wrap" hidden>
          <label for="co-colour-cf">Colour</label>
          <select id="co-colour-cf" data-name="a colour"><option value="">Choose black or grey</option><option>Black</option><option>Grey</option></select>
        </div>
        <div class="field" id="co-colour-wrap">
          <label for="co-colour">Colour preference <span class="opt">(optional)</span></label>
          <input type="text" id="co-colour" autocomplete="off" placeholder="e.g. black, tan" enterkeyhint="next">
        </div>
        <div class="field">
          <label for="co-replica">Your replica</label>
          <input type="text" id="co-replica" required data-name="your replica's make and model" autocomplete="off" enterkeyhint="next">
          <p class="hint">So I can check it fits before printing</p>
        </div>
        <div class="row2">
          <div class="field">
            <label for="co-name">Your name</label>
            <input type="text" id="co-name" required data-name="your name" autocomplete="name" enterkeyhint="next">
          </div>
          <div class="field">
            <label for="co-email">Email</label>
            <input type="email" id="co-email" required pattern="[^@]+@[^@]+[.][^@]+" data-name="your email" autocomplete="email" inputmode="email" enterkeyhint="next">
          </div>
        </div>
        <div class="field">
          <label for="co-notes">Anything else <span class="opt">(optional)</span></label>
          <textarea id="co-notes" rows="2" placeholder="Anything I should know"></textarea>
        </div>
        <div class="field" id="co-age-wrap" hidden>
          <label class="check" for="co-age"><input type="checkbox" id="co-age" value="yes" data-name="a tick to confirm you're 18 or over"><span>I'm 18 or over. Airsoft parts are only sold to adults.</span></label>
        </div>
        <p class="status" id="co-status" role="status" aria-live="polite"></p>
        <p class="privacy">Prices include UK postage. You pay by PayPal on the next screen. I'll only use your details for this order.</p>
      </div>
      <div class="sheet-foot" id="co-foot">
        <div class="field co-qty-field">
          <label for="co-qty">How many</label>
          <div class="qty">
            <button type="button" id="co-minus" aria-label="One fewer">&#8722;</button>
            <input type="number" id="co-qty" min="1" max="5" value="1" inputmode="numeric" data-name="how many">
            <button type="button" id="co-plus" aria-label="One more">+</button>
          </div>
        </div>
        <div class="co-total"><span class="hint">Total</span><b id="co-total" aria-live="polite">&#163;0</b></div>
        <button class="btn" type="submit" id="co-send">Send order</button>
      </div>
      <div class="done" id="co-done" hidden>
        <h3 id="co-done-h">Order sent</h3>
        <p id="co-done-text"></p>
        <p><a class="btn pay" id="co-pay" href="https://paypal.me/JoshJamesff" target="_blank" rel="noopener">Pay with PayPal</a></p>
        <p class="small">If it turns out not to fit your replica, I'll refund you in full.</p>
        <p><button type="button" class="act" id="co-done-close">Back to the shop</button></p>
      </div>
    </form>
  </dialog>
"""


# ---------------------------------------------------------------- prices (one file: source/prices.json)
with open(os.path.join(HERE, "prices.json")) as fh:
    PRICES = json.load(fh)
PRICES_JSON = json.dumps(PRICES, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def gbp(n):
    return "&#163;%s" % (("%.2f" % n).rstrip("0").rstrip(".") if n % 1 else "%d" % n)


def apply_shop_prices(data):
    """Shop kit prices come from prices.json "shop" (and live from the staff page), matched by part code."""
    m = re.search(r'(id="approved-data">\s*)(\[[\s\S]*?\])(\s*</script>)', data)
    items = json.loads(m.group(2))
    by_code = {x["code"]: x for x in PRICES.get("shop", {}).get("items", [])}
    for it in items:
        base = re.sub(r"-R\d+$", "", it.get("code", ""))
        cfg = by_code.get(base)
        if not cfg or not it.get("options"):
            continue
        assert len(cfg["options"]) == len(it["options"]), "prices.json shop %s: needs one price per material option" % base
        for o, c in zip(it["options"], cfg["options"]):
            o["price"] = gbp(c["price"]).replace("&#163;", "£")
        it["price"] = it["options"][0]["price"]
    lines = ",\n    ".join(json.dumps(i, ensure_ascii=False, separators=(",", ":")) for i in items)
    return data[:m.start(2)] + "[\n    " + lines + "\n  ]" + data[m.end(2):]


DATA = apply_shop_prices(DATA)
PRICES_TAG = '\n  <!-- PRICES: starting values from source/prices.json. Live prices come from the staff page via /api/prices -->\n  <script type="application/json" id="fp-prices">%s</script>\n' % PRICES_JSON


# PARTS: past custom parts people can reorder by code on the Shop page. Shop kit with a
# "code" is added automatically. One entry per design, newest revision last, e.g.
#   {"base": "FP-REP-0004", "name": "Oven knob, D-shaft", "spec": "ASA, black",
#    "revisions": [{"rev": 1, "date": "2026-11", "note": "First version"}]},
PARTS = []


def parts_json():
    items = json.loads(re.search(r'id="approved-data">([\s\S]*?)</script>', DATA).group(1))
    out = []
    for i, it in enumerate(items):
        m = re.fullmatch(r"(FP-(?:AIR|TAB|LAB|REP|PRO)-\d{4})-R(\d{1,2})", it.get("code", ""))
        if not m:
            assert not it.get("code"), "kit item %r: part code must look like FP-AIR-0001-R1" % it["name"]
            continue
        out.append({"base": m.group(1), "name": it["name"], "spec": it.get("spec", ""), "shop": i,
                    "revisions": [{"rev": int(m.group(2)), "date": "", "note": "Current version"}]})
    for p in PARTS:
        assert re.fullmatch(r"FP-(AIR|TAB|LAB|REP|PRO)-\d{4}", p["base"]), "PARTS: bad code %r" % p["base"]
        out.append(p)
    bases = [p["base"] for p in out]
    assert len(bases) == len(set(bases)), "a part code is used twice"
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


LAYERS_SVG = """<svg class="layers" viewBox="0 0 320 170" role="img" aria-label="The same bar printed two ways. Lying flat, the load runs along the layers and it's strong. Standing up, the load pulls the layers apart and it's weak.">
<g transform="translate(16 36)">%s<path d="M60 -24v16M54 -14l6 6 6-6" fill="none" stroke="#EEE9DD" stroke-width="2"/>
<text x="60" y="88" text-anchor="middle" font-size="12" fill="#8C9A52" font-family="IBM Plex Mono,monospace" font-weight="700">STRONG</text>
<text x="60" y="104" text-anchor="middle" font-size="10" fill="#A9A597" font-family="IBM Plex Mono,monospace">printed flat</text></g>
<g transform="translate(214 10)">%s<path d="M-6 52h72" stroke="#E8705F" stroke-width="2" stroke-dasharray="5 3"/>
<text x="30" y="140" text-anchor="middle" font-size="12" fill="#E8705F" font-family="IBM Plex Mono,monospace" font-weight="700">WEAK</text>
<text x="30" y="156" text-anchor="middle" font-size="10" fill="#A9A597" font-family="IBM Plex Mono,monospace">printed standing up</text></g></svg>""" % (
    "".join('<rect x="0" y="%d" width="120" height="8" fill="#F4C21B" opacity="%s"/>' % (i * 9, ".55" if i % 2 == 0 else ".85") for i in range(7)),
    "".join('<rect x="0" y="%d" width="60" height="13.5" fill="#B39B70" opacity="%s"/>' % (i * 15, ".5" if i % 2 == 0 else ".8") for i in range(8)))

D_PRICE = PRICES["drawer"]
R_PRICE = PRICES["rack"]

SHOP_MTM = """
  <section id="mtm" aria-labelledby="mtm-h">
    <p class="label">Sized to your kit</p>
    <h2 id="mtm-h">Made to measure</h2>
    <div class="mtm">
      <a class="item" href="drawer-baseplates.html">
        <span class="pass">NEW</span>
        <h3>Drawer baseplates</h3>
        <p class="body">Type in your drawer size and get a Gridfinity-compatible grid that fills it edge to edge.</p>
        <p class="price">From __D_FROM__</p>
      </a>
      <a class="item" href="rack-faceplates.html">
        <span class="pass">NEW</span>
        <h3>10-inch rack faceplates</h3>
        <p class="body">1U and 2U panels with cut-outs for your Pi, NUC, switch or keystone jacks.</p>
        <p class="price">From __R_FROM__</p>
      </a>
    </div>
    <p class="rule"><b>Not sure it'll fit?</b> For custom parts there's a <a href="fit-slice.html">Fit-slice</a>: a small test print of just the bit that has to fit, credited to your order.</p>
  </section>
"""

SHOP = """
  <header class="head">
    <p class="label">Printed to order</p>
    <h1>Airsoft kit for sale</h1>
    <p class="intro">Tough PETG or stiffer carbon-fibre PETG. Prices include UK postage, and you pay by PayPal when you order. After something else? <a href="request.html">Ask for a custom print</a>.</p>
    <nav class="jump" aria-label="On this page"><a class="hot" href="#approved">Kit</a>__MTM_JUMP__<a href="#reorder">Reorder by code</a><a href="#specs">Specs</a></nav>
  </header>

  <section id="approved" aria-label="Kit for sale">
    <div class="approved" id="approved-list" style="margin-top:0"></div>
    <div class="empty" id="approved-empty" style="margin-top:0">
      <b>Nothing listed yet</b>
      <p>New kit gets listed here once it's been printed and tested.</p>
    </div>
    <p class="rule"><b>Airsoft:</b> accessories and parts for airsoft replicas only, sold to over-18s. No complete replicas, and nothing that fits a real firearm.</p>
  </section>

__MTM_SECTION__
  <section id="reorder" aria-labelledby="reorder-h">
    <div class="reorder-box">
      <p class="label">Had one before?</p>
      <h2 id="reorder-h">Reorder by part code</h2>
      <p class="hint" style="margin-top:10px;max-width:56ch">Every part has a code on its bag label and order email, like FP-AIR-0001-R1: the type, a design number and the revision. Type it in to get the same again.</p>
      <form class="code-form" id="code-form" role="search" novalidate>
        <label class="vh" for="code-in">Part code</label>
        <input type="text" id="code-in" placeholder="FP-AIR-0001-R1" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="search">
        <button class="btn" type="submit">Find it</button>
      </form>
      <div id="code-out" aria-live="polite" hidden></div>
    </div>
  </section>

  <section id="specs" aria-labelledby="expect-h">
    <p class="label">Before you order</p>
    <h2 id="expect-h">What to expect from a print</h2>
    <div class="expect">
      <details class="extra">
        <summary>Tolerances: how close to size</summary>
        <div class="scroll-x" role="region" aria-label="Tolerances" tabindex="0">
        <table class="spec-table">
          <thead><tr><th scope="col">Feature</th><th scope="col">Typical</th><th scope="col">What it means</th></tr></thead>
          <tbody>
            <tr><th scope="row">Length and width</th><td class="n">&#177;0.2 mm</td><td>On parts under 100 mm. About &#177;0.1% beyond that.</td></tr>
            <tr><th scope="row">Height</th><td class="n">&#177;0.1 mm</td><td>Rounded to the layer height, 0.2 mm as standard.</td></tr>
            <tr><th scope="row">Holes</th><td class="n">0.1&#8211;0.3 mm small</td><td>Holes print undersize, so I oversize them in the design or ream them.</td></tr>
            <tr><th scope="row">Press fit</th><td class="n">0&#8211;0.1 mm gap</td><td>Magnets, dowels, bearings. Worth a Fit-slice first.</td></tr>
            <tr><th scope="row">Sliding fit</th><td class="n">0.2 mm gap</td><td>Lids, sleeves, anything that slides by hand.</td></tr>
            <tr><th scope="row">Free fit</th><td class="n">0.3&#8211;0.4 mm gap</td><td>Hinges and pivots that need to move freely.</td></tr>
            <tr><th scope="row">Threads</th><td class="n">M5 and up</td><td>Smaller than M5 gets brass heat-set inserts.</td></tr>
          </tbody>
        </table>
        </div>
        <p class="hint">Bambu Lab H2S, 0.4 mm nozzle, dried filament. Typical figures, not a guarantee for every shape.</p>
      </details>
      <details class="extra">
        <summary>Layer direction: why it matters</summary>
        <p>A print is strongest along its layers and weakest between them, a bit like wood splitting along the grain. I turn each part so the load runs along the layers. A hook printed lying flat can be several times stronger than the same hook printed standing up.</p>
        __LAYERS__
        <p class="hint">Tell me how the part gets loaded and I'll pick the direction.</p>
      </details>
      <details class="extra">
        <summary>Materials: which one for what</summary>
        <div class="scroll-x" role="region" aria-label="Materials" tabindex="0">
        <table class="spec-table">
          <thead><tr><th scope="col">Material</th><th scope="col">Heat</th><th scope="col">Sunlight</th><th scope="col">Knocks</th><th scope="col">Best for</th></tr></thead>
          <tbody>
            <tr><th scope="row">PETG</th><td class="n">~70 &#176;C</td><td>Fair</td><td>Good</td><td>Most working parts. The shop standard.</td></tr>
            <tr><th scope="row">Carbon-fibre PETG</th><td class="n">~75 &#176;C</td><td>Fair</td><td>Good, stiffer</td><td>Rails and parts that mustn't flex</td></tr>
            <tr><th scope="row">ASA</th><td class="n">~95 &#176;C</td><td>Excellent</td><td>Good</td><td>Outdoors, in the sun, in a car</td></tr>
            <tr><th scope="row">PLA</th><td class="n">~55 &#176;C</td><td>Poor</td><td>Brittle</td><td>Indoor display pieces and prototypes</td></tr>
            <tr><th scope="row">TPU</th><td class="n">&#8211;</td><td>Fair</td><td>Flexible</td><td>Grips, bumpers, gaskets</td></tr>
          </tbody>
        </table>
        </div>
        <p class="hint">Heat is the typical softening point from the makers' datasheets. It varies by brand.</p>
      </details>
    </div>
  </section>

  <div class="more">
    <p>Need something that isn't here? Send a photo and I'll quote for a custom part, or <a href="request.html#estimate">get a rough price</a> from an STL first.</p>
    <a class="act" href="request.html">Request a custom part</a>
  </div>
""" + DATA + LIGHTBOX + CHECKOUT + PRICES_TAG + """
  <script type="application/json" id="parts-data">__PARTS__</script>
"""

def fitslice_html():
    fs = PRICES["fitSlice"]
    chips = ['<label class="chip"><input type="radio" name="fit_slice" value="No thanks" checked><span>No thanks</span></label>']
    for i, o in enumerate(fs["options"]):
        chips.append('<label class="chip"><input type="radio" name="fit_slice" value="%s" data-i="%d"><span>%s &#183; <span data-price="fitSlice.options.%d.price">%s</span></span></label>'
                     % (esc(o["label"]), i, esc(o["label"].replace("Fit-slice, ", "")), i, gbp(o["price"])))
    low = '<span data-price="fitSlice.options.0.price">%s</span>' % gbp(fs["options"][0]["price"])
    return """        <fieldset class="field" id="fit-slice">
          <legend class="legend">Fit-slice first? <span class="opt">(optional)</span></legend>
          <p class="hint">If it has to fit something, I print just the part that matters, from %s, and post it. You try it and tell me tight, right or loose, and I adjust before printing the whole thing. The slice comes off your order if you go ahead within %d days.</p>
          <div class="chips">%s</div>
          <details class="extra">
            <summary>How a Fit-slice works</summary>
            <ol class="steps slice-steps">
              <li><span><b>Quote.</b> We agree the design and the price.</span></li>
              <li><span><b>Slice posted.</b> Just the critical section, as a Large Letter (%s).</span></li>
              <li><span><b>You try it</b> and tell me: too tight, just right or too loose, and roughly by how much.</span></li>
              <li><span><b>Full part printed</b> with the adjustment. If it's out by more than 0.3 mm, a second slice is free.</span></li>
              <li><span><b>Delivered,</b> and the fit is saved against the part code for reorders.</span></li>
            </ol>
          </details>
        </fieldset>
""" % (low, fs["creditDays"], "".join(chips), ", ".join('%s <span data-price="fitSlice.options.%d.price">%s</span>' % (o["label"].replace("Fit-slice, ", ""), i, gbp(o["price"])) for i, o in enumerate(fs["options"])))


REQUEST = """
  <header class="head">
    <p class="label">Made to order</p>
    <h1>Custom prints</h1>
    <p class="intro">Pick what you're bringing below — I'll show just the bits you need, and reply by email with a confirmed price before you pay.</p>
  </header>

  <div id="flow-root" class="flow-root" data-flow="custom">
    <div class="flow-tabs" role="group" aria-label="Step 1: What are you bringing?">
      <button type="button" class="flow-btn" data-flow-btn="custom" aria-pressed="true">
        <span class="fb-k">01 &#183; Custom or repair</span>
        <span class="fb-t">Design or fix a part</span>
        <span class="fb-d">Broken clip, bracket, organiser or mount, made from photos &amp; sizes.</span>
      </button>
      <button type="button" class="flow-btn" data-flow-btn="print" aria-pressed="false">
        <span class="fb-k">02 &#183; Print a file</span>
        <span class="fb-t">Print a model I found</span>
        <span class="fb-d">Paste a MakerWorld, Cults3D or Printables link, or check an STL file.</span>
      </button>
      <button type="button" class="flow-btn" data-flow-btn="comms" aria-pressed="false">
        <span class="fb-k">03 &#183; Teams &amp; mapping</span>
        <span class="fb-t">Nodes, ATAK &amp; watches</span>
        <span class="fb-d">UK 868 MHz Meshtastic nodes, ATAK config packs and marshal watches.</span>
      </button>
    </div>

    <!-- SERVICES: shown upfront when Comms & mapping mode is active -->
    <section id="comms" aria-labelledby="comms-h" hidden>
      <p class="label">For teams</p>
      <h2 id="comms-h">Comms and mapping</h2>
      <div class="approved">
        <article class="item">
          <div class="gal"><img class="cardpic" src="img/node-card.jpg" alt="Meshtastic node in a tan printed case with its antenna fitted" loading="lazy"></div>
          <span class="pass">NEW</span>
          <h3>Meshtastic nodes</h3>
          <p class="spec">Built, flashed and set up for the UK 868 MHz band</p>
          <p class="body">Text and position sharing for your team with no phone signal needed. Each node comes in a printed case, ready to pair with your phone.</p>
          <p class="credit">Quoted by email</p>
          <div class="acts"><a class="act buy" href="#ask-meshtastic">Enquire about nodes</a></div>
        </article>
        <article class="item">
          <span class="pass">NEW</span>
          <h3>ATAK team setup</h3>
          <p class="spec">Setup help and a team config pack</p>
          <p class="body">I get your team onto ATAK so everyone sees each other on one map: app setup, a config pack for your players and a walkthrough.</p>
          <p class="credit">Quoted by email</p>
          <div class="acts"><a class="act buy" href="#ask-atak">Enquire about ATAK</a><a class="act" href="atak-watches.html">Watch library</a></div>
        </article>
        <article class="item">
          <span class="pass">NEW</span>
          <h3>ATAK marshal watches</h3>
          <p class="spec">Approved Wear OS 5+ watches &#183; setup and updates</p>
          <p class="body">Glove-friendly radial dial, SOS, canned radio comms and an always-on watch face paired to your Android phone running ATAK.</p>
          <p class="credit">Used watch + &#163;20 setup and updates</p>
          <div class="acts"><a class="act buy" href="atak-watches.html">Browse watches</a><a class="act" href="#ask-watch">Enquire</a></div>
        </article>
      </div>
    </section>

    <section id="estimate" aria-labelledby="est-h">
      <details class="est-drawer" id="est-drawer">
        <summary>
          <div class="est-sum-copy">
            <span class="label">Optional ballpark calculator</span>
            <b id="est-h">Want a rough price first?</b>
            <span>Drop in an STL file or type rough dimensions to see a ballpark with UK postage.</span>
          </div>
          <span class="est-pill">Calculator &#9662;</span>
        </summary>
        <div class="ticket">
          <div class="ticket-head"><span>Estimate</span><span>Not a final price</span></div>
          <div class="est-body">
            <div class="est-inputs">
            <fieldset class="field">
              <legend class="legend">What have you got?</legend>
              <div class="chips">
                <label class="chip"><input type="radio" name="est-mode" value="stl" checked><span>An STL file</span></label>
                <label class="chip"><input type="radio" name="est-mode" value="size"><span>Just the size</span></label>
              </div>
            </fieldset>
            <div id="est-stl" class="field">
              <input type="file" id="est-file" class="vh" accept=".stl,model/stl,application/sla,application/vnd.ms-pki.stl">
              <label class="drop" id="est-drop" for="est-file"><b id="est-drop-t">Drop an STL here</b><span>or tap to choose one. Binary or ASCII, up to 80 MB.</span></label>
              <p class="status" id="est-file-status" role="status" aria-live="polite"></p>
              <fieldset class="field" id="est-units-wrap" hidden>
                <legend class="legend">Units in the file</legend>
                <div class="chips">
                  <label class="chip"><input type="radio" name="est-units" value="mm" checked><span>Millimetres</span></label>
                  <label class="chip"><input type="radio" name="est-units" value="in"><span>Inches</span></label>
                </div>
                <p class="hint" id="est-units-hint" hidden>It's tiny in millimetres. If it was drawn in inches, switch to inches.</p>
              </fieldset>
            </div>
            <div id="est-size" class="field" hidden>
              <div class="row3e">
                <div class="field"><label for="est-l">Length, mm</label><input type="number" id="est-l" value="80" min="1" max="2000" step="any" inputmode="decimal"></div>
                <div class="field"><label for="est-w">Width, mm</label><input type="number" id="est-w" value="50" min="1" max="2000" step="any" inputmode="decimal"></div>
                <div class="field"><label for="est-z">Height, mm</label><input type="number" id="est-z" value="30" min="1" max="2000" step="any" inputmode="decimal"></div>
              </div>
              <div class="field">
                <label for="est-solid">How solid is it? <b id="est-solid-v">40%</b> of the box it fits in</label>
                <input type="range" id="est-solid" min="5" max="100" step="5" value="40">
                <p class="hint">A solid block is 100%. A bracket or an open box is often 15 to 40%.</p>
              </div>
            </div>
            <div class="row2">
              <div class="field"><label for="est-mat">Material</label><select id="est-mat"></select><p class="hint" id="est-mat-note"></p></div>
              <div class="field"><label for="est-str">Strength</label><select id="est-str"></select><p class="hint" id="est-str-note"></p></div>
            </div>
            <div class="row2">
              <div class="field"><label for="est-design">Design work</label><select id="est-design"></select></div>
              <div class="field"><label for="est-qty">How many?</label><input type="number" id="est-qty" min="1" max="500" value="1" inputmode="numeric"></div>
            </div>
            </div>
            <div class="est-out" aria-live="polite">
              <p class="hint" id="est-empty">Add a file or a size to see a price.</p>
              <div id="est-result" hidden>
                <p class="est-fit" id="est-fit"></p>
                <dl class="est-lines" id="est-lines"></dl>
                <div class="est-total"><span>About, with UK postage</span><b id="est-total"></b></div>
                <p class="hint" id="est-time"></p>
                <p class="hint" id="est-min" hidden></p>
                <button type="button" class="act buy" id="est-use">Add this to my request</button>
              </div>
            </div>
          </div>
        </div>
      </details>
    </section>

    <div class="req-split">
    <section id="request" aria-labelledby="req-h">
      <p class="label">Step 2 &#183; Job ticket</p>
      <h2 id="req-h">Tell me what you need</h2>
      <div class="ticket">
        <div class="ticket-head"><span>Job ticket</span><span>Reply by email</span></div>
        <p class="preview" id="preview-note" hidden>Preview: the form sends requests once the site is live on Netlify</p>
        <form id="req" name="part-request" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" novalidate>
          <input type="hidden" name="form-name" value="part-request">
          <p class="hp"><label>Leave this empty <input name="bot-field" id="bot-field" tabindex="-1" autocomplete="off"></label></p>
          <!-- Filled in by the shop checkout only. They're here so Netlify keeps them with each order. -->
          <input type="hidden" name="order_item"><input type="hidden" name="order_option"><input type="hidden" name="order_colour"><input type="hidden" name="order_total">
          <!-- Filled in by the page: the rough-price estimate, the part code on reorders and made-to-measure
               orders, and which campaign link brought them (utm.js). Netlify only keeps fields listed here. -->
          <input type="hidden" name="quote_estimate" id="quote_estimate"><input type="hidden" name="part_code"><input type="hidden" name="utm_first"><input type="hidden" name="utm_last"><input type="hidden" name="fit_report">

          <fieldset class="field" id="cat-field">
            <legend class="legend">What's it for?</legend>
            <div class="chips">
            <label class="chip"><input type="radio" name="category" id="cat-repair" value="Repair part" required data-name="what it's for"><span>Repair part</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-home" value="Home and storage"><span>Home and storage</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-tabletop" value="Tabletop"><span>Tabletop</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-airsoft" value="Airsoft"><span>Airsoft</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-comms" value="Comms and mapping"><span>Comms and mapping</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-print" value="Print a file"><span>Print a file I found</span></label>
            <label class="chip"><input type="radio" name="category" id="cat-other" value="Something else"><span>Something else</span></label>
            </div>
          </fieldset>
          <p class="note" id="airsoft-note" hidden>Airsoft accessories and parts only. I don't print complete replicas, or anything that fits a real firearm.</p>
          <div class="field" id="age-wrap" hidden>
            <label class="check" for="age_check"><input type="checkbox" id="age_check" name="age_check" value="Confirmed 18 or over" data-name="a tick to confirm you're 18 or over"><span>I'm 18 or over. Airsoft parts are only sold to adults.</span></label>
          </div>

          <div class="field" id="link-wrap" hidden>
            <label for="file_link">Link to the model</label>
            <input type="url" id="file_link" name="file_link" inputmode="url" autocomplete="off" spellcheck="false" placeholder="https://makerworld.com/en/models/..." pattern="https?://.+[.].+" data-name="the link to the model">
            <p class="hint" id="link-site">MakerWorld, Cults3D, Printables or Thingiverse links all work.</p>
            <label class="check" for="licence_ok"><input type="checkbox" id="licence_ok" name="licence_ok" value="Customer says the licence allows printing for them, or it's their own design" data-name="a tick to confirm the licence"><span>I've checked the licence lets someone else print it for me, or it's my own design.</span></label>
            <p class="note">I check every licence before quoting. Files marked non-commercial (NC) or "personal use only" I can't print for you unless the designer says yes. No copies of official miniatures, and nothing that fits a real firearm.</p>
          </div>

          <div class="note attached" id="est-attached" hidden>
            <span id="est-attached-text"></span>
            <button type="button" class="act" id="est-remove">Remove the estimate</button>
          </div>
          <input type="file" name="model_file" id="model_file" hidden>

          <div class="field">
            <label for="details">What do you need?</label>
            <textarea id="details" name="details" required data-name="what you need" placeholder="The catch on my cupboard door snapped and the maker says it's discontinued. There's a number on the back: ..."></textarea>
          </div>

          <div class="field">
            <span class="legend" id="photos-label">Photos <span class="opt">(optional, up to 3)</span></span>
            <p class="hint">Shoot the part next to a ruler, from the front and the side</p>
            <div class="photos" id="photos" aria-labelledby="photos-label">
              <button type="button" class="add" id="add-photo">+ Add photo</button>
              <span class="hint" id="photo-count" aria-live="polite"></span>
            </div>
            <input type="file" id="photo-picker" accept="image/*" multiple hidden>
            <input type="file" name="photo1" id="photo1" hidden>
            <input type="file" name="photo2" id="photo2" hidden>
            <input type="file" name="photo3" id="photo3" hidden>
          </div>

          <details class="extra">
            <summary>Add make, measurements or quantity <span class="opt">(optional)</span></summary>
            <div class="row3">
              <div class="field">
                <label for="model">Make, model, year</label>
                <input type="text" id="model" name="model" placeholder="Make and model of the item" enterkeyhint="next">
              </div>
              <div class="field">
                <label for="measurements">Measurements in mm</label>
                <input type="text" id="measurements" name="measurements" placeholder="Length 42, width 18, hole 6" enterkeyhint="next">
              </div>
              <div class="field">
                <label for="quantity">How many?</label>
                <input type="number" id="quantity" name="quantity" min="1" max="50" value="1" inputmode="numeric" data-name="how many">
              </div>
            </div>
          </details>

__FITSLICE__
          <div class="row2">
            <div class="field">
              <label for="name">Your name</label>
              <input type="text" id="name" name="name" autocomplete="name" required data-name="your name" enterkeyhint="next">
            </div>
            <div class="field">
              <label for="email">Email</label>
              <input type="email" id="email" name="email" autocomplete="email" inputmode="email" required pattern="[^@]+@[^@]+[.][^@]+" data-name="your email" enterkeyhint="send">
            </div>
          </div>

          <div class="submit">
            <button class="btn" type="submit" id="send">Send request</button>
            <p class="status" id="status" role="status" aria-live="polite"></p>
            <p class="privacy">I'll only use your details to reply to this request</p>
          </div>
        </form>
        <div class="done" id="done" hidden tabindex="-1">
          <h3>Request sent</h3>
          <p>Thanks. I'll reply by email with a price, or questions if I need more detail.</p>
          <p><button type="button" class="act" id="again">Send another request</button></p>
        </div>
      </div>
    </section>

    <div class="req-aside">
      <section aria-labelledby="how-h">
        <p class="label">How it works</p>
        <h2 id="how-h">Photo in, part out</h2>
        <ol class="steps">
          <li><span><b>Send details</b> — a model link, an STL, or photos next to a ruler.</span></li>
          <li><span><b>I reply by email</b> with a firm price, or quick questions if needed.</span></li>
          <li><span><b>You pay by <a href="https://paypal.me/JoshJamesff">PayPal</a></b> once happy with the price (Goods and services).</span></li>
          <li><span><b>Printed, tested &amp; posted</b> across the UK.</span></li>
        </ol>
      </section>

      <section aria-labelledby="make-h">
        <p class="label">What I print</p>
        <h2 id="make-h">Prints that earn their spool</h2>
        <ul class="aside-list">
          <li>__ICON_FIX__<div><strong>Repairs and home</strong>Discontinued clips, brackets and knobs remade from your broken one, plus organisers and holders.</div></li>
          <li>__ICON_DIE__<div><strong>Tabletop</strong>Dice boxes, measuring tools, terrain and resin miniatures.</div></li>
          <li>__ICON_KIT__<div><strong>Airsoft kit</strong>Rails, handguards, pouches and mounts tested at real games. Airsoft only.</div></li>
        </ul>
        <p class="hint" style="margin-top:12px">Need a critical fit checked first? <a href="fit-slice.html">How Fit-slice works &#8594;</a></p>
      </section>
    </div>
    </div>
  </div>

""" + DATA + PRICES_TAG + """
  <script type="application/json" id="jobs-index">__JOBS_INDEX__</script>
"""

# ---------------------------------------------------------------- project gallery (Jobs page)
# PROJECTS: one entry per job. Each becomes a card on the Jobs page; clicking it opens an
# album with every photo, next/previous, swipe and the notes below.
#   id        short web name, lowercase with hyphens (used in links: jobs.html#album-<id>)
#   title     card and album title, sentence case
#   group     "home", "tabletop", "comms" or "airsoft"
#   summary   one or two plain sentences (optional)
#   material  e.g. "PETG-CF, grey" (optional)
#   process   print details, e.g. "Bambu H2S, 0.4 mm nozzle, 1h40" (optional; never filament cost)
#   design    CAD or designer, e.g. "My own design, Fusion" or "Designed by Mr. Fixit" (optional)
#   fits      which replicas or kit it fits (optional)
#   code      part code if it's reorderable, e.g. "FP-AIR-0004-R1" (optional; add it to PARTS too)
#   notes     anything else worth saying (optional)
#   photos    list of {"src", "alt", "caption", "pos"}; first photo is the cover.
#             src is a file in 03-website/photos (copied to img/), alt describes it for screen readers,
#             caption is the short line under the photo, pos is an optional CSS object-position for the cover.
# Leave a field out rather than guess. Airsoft only, "mock suppressors", no home maps or family items in shot.
# Sections show in this order; one with no jobs yet stays hidden.
GROUPS = [("home", "Home and repair"), ("tabletop", "Tabletop"), ("comms", "Comms and mapping"), ("airsoft", "Airsoft")]
PROJECTS = [
    {"id": "mcx-hand-rail", "title": "MCX hand rail", "group": "airsoft",
     "summary": "Printed handguard rail for an airsoft MCX, with angled slots. Shown fitted, close up and side on.",
     "fits": "Airsoft MCX replicas",
     # The older side-on photo looked like the same part as the newer handguard, so all three sit in one album.
     "photos": [
         {"src": "img/work-mcx-fitted.jpg", "alt": "Airsoft MCX held up side-on, with the printed handguard fitted", "caption": "Fitted", "pos": "32% 50%"},
         {"src": "img/work-mcx-handguard.jpg", "alt": "Black printed MCX handguard with angled slots, held in a hand", "caption": "Close up"},
         {"src": "img/work-mcx.jpg", "alt": "Airsoft MCX rifle with a printed handguard rail, side view", "caption": "Side view"}]},
    {"id": "tac-41-rail", "title": "TAC-41 handguard rail", "group": "airsoft",
     "design": "My own design", "fits": "Airsoft TAC-41 replicas",
     "photos": [{"src": "img/work-rail.jpg", "alt": "Printed handguard rail for a TAC-41 airsoft rifle, held in a hand", "caption": "TAC-41 handguard rail"}]},
    {"id": "aap-conversion-kit", "title": "AAP conversion kit", "group": "airsoft",
     "summary": "Rails and a slotted handguard for an AAP conversion.", "material": "Carbon-fibre filament, blue",
     "photos": [
         {"src": "img/work-aap-handguard.jpg", "alt": "Blue carbon-fibre handguard with slots, on a windowsill", "caption": "Handguard"},
         {"src": "img/work-aap-rails.jpg", "alt": "Blue carbon-fibre rail sections laid out on a windowsill", "caption": "Rail sections"}]},
    {"id": "kwa-m4-covers-grip", "title": "M-LOK covers and front grip", "group": "airsoft",
     "fits": "KWA M4", "photos": [{"src": "img/work-kwa.jpg", "alt": "KWA M4 airsoft rifle with printed rail covers and a printed front grip", "caption": "On a KWA M4", "pos": "right"}]},
    {"id": "mock-suppressors", "title": "Mock suppressors", "group": "airsoft",
     "summary": "Printed mock suppressors for airsoft replicas.",
     "photos": [
         {"src": "img/work-aug.jpg", "alt": "Airsoft AUG with a printed mock suppressor", "caption": "On an airsoft AUG", "pos": "left"},
         {"src": "img/work-pistols.jpg", "alt": "Two airsoft pistols, each with a printed mock suppressor", "caption": "On two airsoft pistols"}]},
    {"id": "short-accessory-rail", "title": "Short accessory rail", "group": "airsoft",
     "photos": [{"src": "img/work-smallrail.jpg", "alt": "Short black printed accessory rail held in a hand", "caption": "Short accessory rail"}]},
    {"id": "pkm-feed-adaptor", "title": "PKM feed adaptor", "group": "airsoft",
     "photos": [{"src": "img/work-pkm.jpg", "alt": "Small black printed feed adaptor held in a palm", "caption": "PKM feed adaptor"}]},
    {"id": "meshtastic-node", "title": "Meshtastic node", "group": "comms",
     "summary": "A Meshtastic node in a tan printed case, set up for the UK 868 MHz band.",
     "photos": [
         {"src": "img/work-node.jpg", "alt": "Meshtastic node in a tan printed case, held in a hand", "caption": "In the hand"},
         {"src": "img/node-card.jpg", "alt": "Meshtastic node in a tan printed case with its antenna fitted", "caption": "With its antenna fitted"}]},
    {"id": "meshtastic-hub", "title": "Meshtastic hub", "group": "comms",
     "summary": "A Meshtastic hub in a white printed box with an 868 MHz antenna.",
     "photos": [{"src": "img/work-hub.jpg", "alt": "Meshtastic hub in a white printed box with an 868 MHz antenna", "caption": "Meshtastic hub", "pos": "bottom"}]},
    {"id": "wargaming-terrain", "title": "Wargaming terrain", "group": "tabletop",
     "summary": "Ruined buildings, a tower and a graveyard for the tabletop.",
     "photos": [{"src": "img/work-terrain.jpg", "alt": "Printed tabletop terrain: ruined buildings, a tower and a graveyard", "caption": "Wargaming terrain"}]},
]


def check_projects(photo_dir):
    """Stop the build if the gallery data has a mistake, so a broken album never goes live."""
    seen, groups = set(), {g for g, _ in GROUPS}
    allowed = {"id", "title", "group", "summary", "material", "process", "design", "fits", "notes", "photos", "code"}
    for p in PROJECTS:
        where = "project %r" % p.get("id")
        assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p.get("id", "")), where + ": id must be lowercase words joined by hyphens"
        assert p["id"] not in seen, where + ": id used twice"
        seen.add(p["id"])
        assert set(p) <= allowed, where + ": unknown field(s) %s" % sorted(set(p) - allowed)
        assert p.get("title"), where + ": needs a title"
        assert p.get("group") in groups, where + ": group must be one of %s" % sorted(groups)
        assert p.get("photos"), where + ": needs at least one photo"
        for ph in p["photos"]:
            assert ph.get("alt"), where + ": every photo needs alt text"
            assert ph["src"].startswith("img/"), where + ": photo src must start with img/"
            assert os.path.isfile(os.path.join(photo_dir, ph["src"][4:])), where + ": missing photo file " + ph["src"]
        text = " ".join([str(v) for k, v in p.items() if k not in ("photos", "id")] + [ph["alt"] + " " + ph.get("caption", "") for ph in p["photos"]])
        assert not re.search(r"(?<!mock )suppressor", text, re.I), where + ': say "mock suppressor"'


def esc(s):
    return html.escape(s, quote=True)


def jobs_html():
    out = ['''
  <header class="head">
    <p class="label">Off the printer</p>
    <h1>Recent jobs</h1>
    <p class="intro">Parts and builds I've printed lately. Open a job to see every photo and the notes.</p>
  </header>
''']
    used = [(g, label) for g, label in GROUPS if any(p["group"] == g for p in PROJECTS)]
    btns = ['<button type="button" data-group="all" aria-pressed="true">All</button>'] + [
        '<button type="button" data-group="%s" aria-pressed="false">%s</button>' % (g, esc(label)) for g, label in used]
    out.append('  <div class="filters" id="job-filters" role="group" aria-label="Show jobs">%s<span class="hint" id="job-count" aria-live="polite">%d jobs</span></div>\n'
               % ("".join(btns), len(PROJECTS)))
    for g, label in GROUPS:
        ps = [p for p in PROJECTS if p["group"] == g]
        if not ps:
            continue
        out.append('\n  <section data-group="%s" aria-labelledby="jobs-%s">\n    <h2 id="jobs-%s">%s</h2>\n    <ul class="projects" role="list">\n' % (g, g, g, esc(label)))
        for p in ps:
            cover, n = p["photos"][0], len(p["photos"])
            pos = ' style="object-position:%s"' % esc(cover["pos"]) if cover.get("pos") else ""
            out.append(
                '      <li><a class="proj%s" href="#album-%s" data-album="%s">'
                '<span class="proj-pic"><img src="%s" alt="%s" loading="lazy" decoding="async"%s>'
                '<span class="proj-n">%s</span></span>'
                '<span class="proj-t">%s</span></a></li>\n'
                % (" multi" if n > 1 else "", p["id"], p["id"], esc(cover["src"]), esc(cover["alt"]), pos,
                   "%d photos" % n if n > 1 else "1 photo", esc(p["title"])))
        out.append('    </ul>\n  </section>\n')
    labels = dict(GROUPS)
    data = [dict(p, groupLabel=labels[p["group"]]) for p in PROJECTS]
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out.append('''
  <div class="more">
    <p>Want something like this? Send a photo or a description and I'll quote for it.</p>
    <a class="act" href="request.html">Request a custom part</a>
  </div>

  <script type="application/json" id="projects-data">%s</script>
  <dialog id="album" class="album" aria-labelledby="al-title">
    <div class="al-stage">
      <div class="al-track" id="al-track" aria-live="polite"></div>
      <button type="button" class="al-nav al-prev" id="al-prev" aria-label="Previous photo">&#8249;</button>
      <button type="button" class="al-nav al-next" id="al-next" aria-label="Next photo">&#8250;</button>
      <span class="al-count" id="al-count"></span>
    </div>
    <div class="al-info">
      <div class="al-top">
        <p class="label" id="al-group"></p>
        <button type="button" class="al-close" id="al-close" aria-label="Close album">Close</button>
      </div>
      <h2 id="al-title"></h2>
      <p class="al-caption" id="al-caption"></p>
      <div class="al-thumbs" id="al-thumbs" role="group" aria-label="All photos"></div>
      <p class="al-summary" id="al-summary"></p>
      <dl class="al-spec" id="al-spec"></dl>
      <p class="al-notes" id="al-notes"></p>
      <p class="al-warn" id="al-airsoft" hidden>Accessory for airsoft replicas only, sold to over-18s. Nothing here fits a real firearm.</p>
      <a class="act buy" id="al-like" href="request.html">Request something like this</a>
    </div>
  </dialog>
''' % blob)
    return "".join(out)


MINIS = """
  <header class="head">
    <p class="label">Resin printed</p>
    <h1>Miniatures</h1>
    <p class="intro">Resin-printed figures for tabletop wargames, in 28 mm and 32 mm scale or whatever your game uses. Fine detail that filament printing can't reach.</p>
    <div class="acts" style="margin-top:8px"><a class="act buy" href="request.html#ask-minis">Get a quote</a></div>
  </header>

  <section aria-labelledby="minis-what">
    <p class="label">What I print</p>
    <h2 id="minis-what">Figures, units and bits</h2>
    <div class="approved minis-grid">
      <article class="item">
        <h3>Single figures</h3>
        <p class="body">Characters, heroes and centrepiece models, printed one at a time.</p>
      </article>
      <article class="item">
        <h3>Squads and units</h3>
        <p class="body">Matching sets for a whole unit, quoted per batch.</p>
      </article>
      <article class="item">
        <h3>Bits and conversions</h3>
        <p class="body">Heads, weapons, shoulder pads and other parts for kitbashing.</p>
      </article>
      <article class="item">
        <h3>Bases and scatter</h3>
        <p class="body">Scenic bases and small terrain pieces to match your army.</p>
      </article>
    </div>
  </section>

  <section aria-labelledby="minis-how">
    <p class="label">Three steps</p>
    <h2 id="minis-how">How it works</h2>
    <ol class="steps steps-h">
      <li><span><b>Send the file or a link</b> to the model you want, with how many and what scale.</span></li>
      <li><span><b>I check the licence and quote</b> by email. Price depends on size and how many.</span></li>
      <li><span><b>Printed, washed and cured,</b> then posted. Tell me if you want supports removed or left on.</span></li>
    </ol>
    <p class="rule"><b>What I can print:</b> your own sculpts, and files from designers whose licence allows printing for other people. No scans or copies of official miniatures from any games company.</p>
  </section>

  <div class="more">
    <p>Got a model in mind? Send the link and I'll tell you whether I can print it and what it costs.</p>
    <a class="act" href="request.html#ask-minis">Get a quote</a>
  </div>
"""

# ---------------------------------------------------------------- made to measure
def measure_order(what):
    return """
      <div class="m-order" id="m-order" hidden>
        <form id="mo-form" novalidate>
          <p class="label">Order this %s</p>
          <p class="hp"><label>Leave this empty <input id="mo-bot" tabindex="-1" autocomplete="off"></label></p>
          <div class="row2">
            <div class="field"><label for="mo-name">Your name</label><input type="text" id="mo-name" required data-name="your name" autocomplete="name" enterkeyhint="next"></div>
            <div class="field"><label for="mo-email">Email</label><input type="email" id="mo-email" required pattern="[^@]+@[^@]+[.][^@]+" data-name="your email" autocomplete="email" inputmode="email" enterkeyhint="next"></div>
          </div>
          <div class="field"><label for="mo-colour">Colour preference <span class="opt">(optional)</span></label><input type="text" id="mo-colour" autocomplete="off" placeholder="e.g. black, grey, tan"></div>
          <div class="field"><label for="mo-notes">Anything else <span class="opt">(optional)</span></label><textarea id="mo-notes" rows="2" placeholder="Anything I should know"></textarea></div>
          <div class="submit">
            <button class="btn" type="submit" id="mo-send">Send order</button>
            <p class="status" id="mo-status" role="status" aria-live="polite"></p>
            <p class="privacy">Prices include UK postage. You pay by PayPal on the next screen. I check every layout before printing and email you if something doesn't add up. I'll only use your details for this order.</p>
          </div>
        </form>
        <div class="done" id="mo-done" hidden>
          <h3 id="mo-done-h" tabindex="-1">Order sent</h3>
          <p id="mo-done-text"></p>
          <p><a class="btn pay" id="mo-pay" href="https://paypal.me/JoshJamesff" target="_blank" rel="noopener">Pay with PayPal</a></p>
          <p><button type="button" class="act" id="mo-again">Change the layout</button></p>
        </div>
      </div>
""" % what


def measure_head(current, label, title, intro):
    links = [("tools.html", "All tools"), ("drawer-baseplates.html", "Drawer baseplates"), ("rack-faceplates.html", "Rack faceplates"), ("fit-slice.html", "Fit-slice")]
    nav_label = "Made to measure"
    if not SHOW_MADE_TO_MEASURE:
        links = [("tools.html", "&#8592; All tools")]
        nav_label = "Back to tools"
    sub = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else "", t) for h, t in links)
    return """
  <header class="head">
    <p class="label">%s</p>
    <h1>%s</h1>
    <p class="intro">%s</p>
    <nav class="subnav" aria-label="%s">%s</nav>
  </header>
""" % (label, title, intro, nav_label, sub)


DRAWER_PAGE = measure_head("drawer-baseplates.html", "Made to measure", "Drawer baseplates",
    "Type in the inside of your drawer and get a Gridfinity-compatible baseplate that fills it, with padding round the edges so it can't slide. Any Gridfinity bin clicks onto it.") + """
  <section aria-labelledby="dz-h">
    <h2 id="dz-h" class="vh">Size your baseplate</h2>
    <div class="ticket m-grid" id="measure" data-measure="drawer">
      <div class="ticket-head"><span>Drawer baseplate</span><span>42 mm grid</span></div>
      <div class="m-inputs">
        <div class="row3e">
          <div class="field"><label for="d-w">Width, mm</label><input type="number" id="d-w" value="400" min="50" max="1200" step="any" inputmode="decimal"></div>
          <div class="field"><label for="d-d">Depth, mm</label><input type="number" id="d-d" value="300" min="50" max="1200" step="any" inputmode="decimal"></div>
          <div class="field"><label for="d-h">Height, mm</label><input type="number" id="d-h" value="70" min="10" max="300" step="any" inputmode="decimal"></div>
        </div>
        <p class="hint">Measure the inside at the bottom of the drawer, wall to wall. Height is from the drawer floor to whatever sits above it.</p>
        <fieldset class="field">
          <legend class="legend">Clearance each side</legend>
          <div class="chips">
            <label class="chip"><input type="radio" name="d-clr" value="1" checked><span>1 mm, snug</span></label>
            <label class="chip"><input type="radio" name="d-clr" value="1.5"><span>1.5 mm, easy in</span></label>
          </div>
        </fieldset>
        <label class="check" for="d-pad"><input type="checkbox" id="d-pad" checked><span>Pad the edge tiles to fill the leftover gap, so the grid can't slide about</span></label>
        <fieldset class="field">
          <legend class="legend">Bins</legend>
          <div class="chips">
            <label class="chip"><input type="radio" name="d-bins" value="none" checked><span>Baseplate only</span></label>
            <label class="chip"><input type="radio" name="d-bins" value="starter"><span>12 starter bins &#183; __D_STARTER__</span></label>
            <label class="chip"><input type="radio" name="d-bins" value="fill"><span>Fill the drawer &#183; __D_FILL__</span></label>
          </div>
        </fieldset>
      </div>
      <div class="m-side">
        <figure class="m-preview"><div id="m-svg"></div><figcaption id="m-svg-cap"></figcaption></figure>
        <div class="m-result" aria-live="polite">
          <div id="m-msgs"></div>
          <dl class="est-lines" id="m-lines"></dl>
          <div class="est-total"><span>Total, with UK postage</span><b id="m-total">&#8211;</b></div>
        </div>
      </div>
""" + measure_order("baseplate") + """
    </div>
  </section>

  <section aria-labelledby="dz-how">
    <p class="label">Good to know</p>
    <h2 id="dz-how">How it arrives</h2>
    <ol class="steps steps-h">
      <li><span><b>Big drawers come in tiles</b> of up to 8 by 5 cells. They post flat as a Large Letter where they can, and sit side by side in the drawer.</span></li>
      <li><span><b>Each tile is labelled</b> A1, A2, B1 and so on, matching the picture above.</span></li>
      <li><span><b>Bins are sized to your drawer</b> so they don't foul whatever's above it.</span></li>
    </ol>
    <p class="rule"><b>Gridfinity</b> is a free, open storage system on a 42 mm grid. These baseplates follow it, so bins from anyone who makes Gridfinity bins fit too.</p>
  </section>
""" + PRICES_TAG

RACK_PAGE = measure_head("rack-faceplates.html", "Made to measure", "Rack faceplates",
    "Faceplates for 10-inch network racks, with cut-outs sized to your kit: a Raspberry Pi, a NUC, a desktop switch or a row of keystone jacks. Pick a device or type in its size.") + """
  <section aria-labelledby="rk-h">
    <h2 id="rk-h" class="vh">Design your faceplate</h2>
    <div class="ticket m-grid" id="measure" data-measure="rack">
      <div class="ticket-head"><span>10-inch faceplate</span><span>PETG</span></div>
      <div class="m-inputs">
        <fieldset class="field">
          <legend class="legend">Height</legend>
          <div class="chips">
            <label class="chip"><input type="radio" name="r-u" id="r-u1" value="1" checked><span>1U &#183; from __R_1U__</span></label>
            <label class="chip"><input type="radio" name="r-u" id="r-u2" value="2"><span>2U &#183; from __R_2U__</span></label>
          </div>
        </fieldset>
        <div class="field">
          <label for="r-dev">Device</label>
          <select id="r-dev"></select>
          <p class="hint" id="r-dev-note"></p>
        </div>
        <div class="row2" id="r-size" hidden>
          <div class="field"><label for="r-w">Device width, mm</label><input type="number" id="r-w" min="5" max="220" step="any" inputmode="decimal"></div>
          <div class="field"><label for="r-h">Device height, mm</label><input type="number" id="r-h" min="5" max="85" step="any" inputmode="decimal"></div>
        </div>
        <div class="field">
          <label for="r-count">How many side by side?</label>
          <input type="number" id="r-count" min="1" max="12" value="1" inputmode="numeric" style="max-width:120px">
          <p class="hint" id="r-count-hint"></p>
        </div>
        <label class="check" for="r-vents"><input type="checkbox" id="r-vents" checked><span>Vent slots in the spare space</span></label>
      </div>
      <div class="m-side">
        <figure class="m-preview"><div id="m-svg"></div><figcaption id="m-svg-cap"></figcaption></figure>
        <div class="m-result" aria-live="polite">
          <div id="m-msgs"></div>
          <dl class="est-lines" id="m-lines"></dl>
          <div class="est-total"><span>Total, with UK postage</span><b id="m-total">&#8211;</b></div>
        </div>
      </div>
""" + measure_order("faceplate") + """
    </div>
  </section>

  <section aria-labelledby="rk-how">
    <p class="label">Good to know</p>
    <h2 id="rk-how">Fits a standard 10-inch rack</h2>
    <ol class="steps steps-h">
      <li><span><b>254 mm wide</b> with slotted holes for M5 screws or M6 cage nuts, on the usual 236.5 mm spacing.</span></li>
      <li><span><b>A touch under 1U tall</b> (__R_UNDER__ mm short per panel), like metal panels, so stacked plates don't bind.</span></li>
      <li><span><b>Devices in my library</b> are cheaper because the cut-out is already proven. Anything else I design from your measurements.</span></li>
    </ol>
    <p class="rule"><b>Not included:</b> screws, cage nuts and keystone jacks. Tell me in the notes if you want them added.</p>
  </section>
""" + PRICES_TAG


# ---------------------------------------------------------------- tools hub and fit-slice
# One line each, one button each. Plain words: a first-time customer should know which to pick.
TOOLS = [
    ("Get a rough price", "Upload a 3D file or type in a size to see a ballpark price, with UK postage.", "request.html#estimate", "Get a price"),
    ("Print a model I found", "Paste a link from MakerWorld, Printables or similar and I'll quote to print it.", "request.html#ask-print", "Send the link"),
    ("Test the fit first", "Get a small test piece of the bit that has to fit, before the full part. It comes off your bill.", "fit-slice.html", "See how it works"),
    ("Reorder a part", "Type the code from your bag label to order the same part again.", "shop.html#reorder", "Find my part"),
]
TOOLS_PAGE = """
  <header class="head">
    <p class="label">Quick ways to start</p>
    <h1>Tools</h1>
    <p class="intro">Pick the one that fits what you need. Each one ends with a price or an order.</p>
  </header>
  <section aria-label="Tools">
    <div class="toolbox">
""" + "".join("""      <a class="tool" href="%s"><h2>%s</h2><p>%s</p><span class="act">%s &#8594;</span></a>
""" % (h, esc(t), esc(b), esc(c)) for t, b, h, c in TOOLS) + """    </div>
  </section>

  <div class="more">
    <p>Something else? Send a photo and a rough size, and I'll reply by email with a price.</p>
    <a class="act" href="request.html#request">Send a request</a>
  </div>
"""


def fitslice_page():
    fs = PRICES["fitSlice"]
    posts = "".join('<label class="chip"><input type="radio" name="fs-post" value="%s"%s><span>%s &#183; %s</span></label>'
                    % (o["id"], " checked" if i == 0 else "", esc(o["label"].replace("Fit-slice, ", "")), '<span data-price="fitSlice.options.%d.price">%s</span>' % (i, gbp(o["price"]))) for i, o in enumerate(fs["options"]))
    low = '<span data-price="fitSlice.options.0.price">%s</span>' % gbp(fs["options"][0]["price"])
    return measure_head("fit-slice.html", "Test before you commit", "Fit-slice first",
        "If a part has to fit something, I print just the bit that matters, from %s, and post it as a Large Letter. You try it, tell me how it fits, and the full part is printed with the adjustment." % low) + """
  <section aria-labelledby="fs-how">
    <p class="label">Five steps</p>
    <h2 id="fs-how">How it works</h2>
    <ol class="steps steps-5">
      <li><span><b>Quote.</b> We agree the design and the price of the full part.</span></li>
      <li><span><b>Slice posted.</b> Just the critical section: the hole, the clip, the slot.</span></li>
      <li><span><b>You try it</b> and tell me below: too tight, just right or too loose.</span></li>
      <li><span><b>Full part printed</b> with the adjustment. Out by more than 0.3 mm? A second slice is free.</span></li>
      <li><span><b>Delivered,</b> and the fit is saved against the part code for reorders.</span></li>
    </ol>
  </section>

  <div id="fitslice" class="fs-split">
  <section aria-labelledby="fs-cost">
    <p class="label">What it costs</p>
    <h2 id="fs-cost">The slice comes off the bill</h2>
    <div class="ticket fs-calc">
      <div class="ticket-head"><span>Credit</span><span>Valid %d days</span></div>
      <div class="est-body">
        <fieldset class="field"><legend class="legend">Posting</legend><div class="chips">%s</div></fieldset>
        <div class="field"><label for="fs-total">Quoted price of the full part, &#163;</label><input type="number" id="fs-total" value="30" min="1" step="any" inputmode="decimal" style="max-width:160px"></div>
        <p class="note" id="fs-sums" aria-live="polite"></p>
      </div>
    </div>
    <div class="acts" style="margin-top:16px"><a class="act buy" href="request.html#ask-slice">Ask for a fit-slice</a></div>
  </section>

  <section aria-labelledby="fr-h">
    <p class="label">Got your slice?</p>
    <h2 id="fr-h">Tell me how it fits</h2>
    <div class="ticket">
      <div class="ticket-head"><span>Fit report</span><span>Reply by email</span></div>
      <form id="fr-form" novalidate>
        <p class="hp"><label>Leave this empty <input id="fr-bot" tabindex="-1" autocomplete="off"></label></p>
        <div class="field"><label for="fr-ref">Part code or what the part is</label><input type="text" id="fr-ref" required data-name="the part code or what it is" placeholder="FP-REP-0004-R1, or &#8220;dishwasher wheel clip&#8221;" autocomplete="off"></div>
        <fieldset class="field">
          <legend class="legend">How does it fit?</legend>
          <div class="chips">
            <label class="chip"><input type="radio" name="fr-fit" value="tight" required data-name="how it fits"><span>Too tight</span></label>
            <label class="chip"><input type="radio" name="fr-fit" value="right"><span>Just right</span></label>
            <label class="chip"><input type="radio" name="fr-fit" value="loose"><span>Too loose</span></label>
          </div>
        </fieldset>
        <div class="field" id="fr-mm-wrap" hidden>
          <label for="fr-mm">Roughly how much? <b id="fr-mm-v">0.2 mm</b></label>
          <input type="range" id="fr-mm" min="0.1" max="1" step="0.1" value="0.2">
          <p class="hint">A sheet of paper is about 0.1 mm. If it won't go on at all, slide it to the top.</p>
        </div>
        <div class="note" id="fr-next" hidden aria-live="polite"><b id="fr-next-h"></b><br><span id="fr-next-d"></span></div>
        <div class="row2">
          <div class="field"><label for="fr-name">Your name</label><input type="text" id="fr-name" required data-name="your name" autocomplete="name"></div>
          <div class="field"><label for="fr-email">Email</label><input type="email" id="fr-email" required pattern="[^@]+@[^@]+[.][^@]+" data-name="your email" autocomplete="email" inputmode="email"></div>
        </div>
        <div class="field"><label for="fr-notes">Anything else <span class="opt">(optional)</span></label><textarea id="fr-notes" rows="2" placeholder="Which bit is tight, or a photo link"></textarea></div>
        <div class="submit">
          <button class="btn" type="submit" id="fr-send">Send my fit report</button>
          <p class="status" id="fr-status" role="status" aria-live="polite"></p>
        </div>
      </form>
      <div class="done" id="fr-done" hidden>
        <h3 id="fr-done-h" tabindex="-1">Thanks, got it</h3>
        <p>I'll adjust the model and email you before printing the full part.</p>
      </div>
    </div>
  </section>
  </div>
""" % (fs["creditDays"], posts) + PRICES_TAG


STAFF = """
  <header class="head">
    <p class="label">Staff only</p>
    <h1>Staff</h1>
    <p class="intro" id="st-intro">Sign in to see incoming orders and hand jobs over.</p>
  </header>

  <p class="note" id="st-missing" hidden></p>

  <section id="st-login" aria-labelledby="st-login-h" hidden>
    <h2 id="st-login-h" class="vh">Sign in</h2>
    <div class="ticket" style="margin-top:0">
      <div class="ticket-head"><span>Sign in</span><span>Staff and collaborators</span></div>
      <form id="st-form" novalidate>
        <div class="field">
          <label for="st-user-in">Name</label>
          <input type="text" id="st-user-in" name="username" autocomplete="username" autocapitalize="none" spellcheck="false" required data-name="your name" enterkeyhint="next">
        </div>
        <div class="field">
          <label for="st-pass">Password</label>
          <input type="password" id="st-pass" name="password" autocomplete="current-password" required data-name="your password" enterkeyhint="go">
        </div>
        <div class="submit">
          <button class="btn" type="submit" id="st-go">Sign in</button>
          <p class="status" id="st-status" role="status" aria-live="polite"></p>
        </div>
      </form>
    </div>
  </section>

  <div id="st-app" hidden>
    <div class="st-bar"><span>Signed in as <b id="st-me"></b></span><button type="button" class="act" id="st-out">Sign out</button></div>
    <div class="tabs st-views" role="group" aria-label="Staff tools">
      <button type="button" data-view="orders" aria-pressed="true">Orders</button>
      <button type="button" data-view="prices" aria-pressed="false">Prices</button>
    </div>

    <section aria-labelledby="pr-h" id="pr-view" hidden>
      <div class="ob-head">
        <div>
          <p class="label">Price list</p>
          <h2 id="pr-h">Prices</h2>
        </div>
        <p class="hint" id="pr-state" aria-live="polite">Loading&#8230;</p>
      </div>
      <p class="hint" style="margin-top:12px;max-width:62ch">Everything the website prices. Change a number and press Save: the shop, the rough-price estimator, Fit-slice and the made-to-measure pages use it within a minute, no deploy needed. Customers never see filament cost or markup.</p>
      <p class="status err" id="pr-err" hidden></p>
      <form id="pr-form" class="pr-form" novalidate></form>
      <div class="pr-bar">
        <button type="button" class="btn" id="pr-save">Save prices</button>
        <button type="button" class="act" id="pr-reset">Back to starting prices</button>
        <span class="hint" id="pr-status" role="status" aria-live="polite"></span>
      </div>
    </section>

    <section aria-labelledby="ord-h" id="ord-view">
      <div class="ob-head">
        <div>
          <p class="label">Orders board</p>
          <h2 id="ord-h">Orders</h2>
        </div>
        <div class="stats" aria-live="polite">
          <div class="stat"><b id="n-open">0</b><span>Open</span></div>
          <div class="stat money"><b id="n-value">&#163;0</b><span>Orders waiting</span></div>
          <div class="stat"><b id="n-mine">0</b><span>With me</span></div>
          <div class="stat"><b id="n-done">0</b><span>Done</span></div>
        </div>
      </div>
      <div class="st-tools">
        <div class="tabs" role="group" aria-label="Show">
          <button type="button" data-show="open" aria-pressed="true">Open</button>
          <button type="button" data-show="mine" aria-pressed="false">Mine</button>
          <button type="button" data-show="done" aria-pressed="false">Done</button>
          <button type="button" data-show="all" aria-pressed="false">All</button>
        </div>
        <div class="st-right">
          <span class="checked"><span class="dot" id="ord-dot"></span><span id="ord-checked" aria-live="polite">Checking&#8230;</span></span>
          <button type="button" class="act" id="ord-refresh">Refresh</button>
          <button type="button" class="act" id="sound" aria-pressed="false">Sound off</button>
        </div>
      </div>
      <p class="status err" id="ord-err" hidden></p>
      <div class="st-list" id="ord-list"></div>
      <p class="empty" id="ord-empty" hidden></p>
    </section>
  </div>
"""


WATCHES_CATALOG = [
    {
        "id": "gw4-44",
        "code": "OPT 01",
        "badge": "Budget pick",
        "name": "Galaxy Watch 4 (44 mm)",
        "shortName": "Watch 4 (44 mm)",
        "price": "£30–£45",
        "allIn": "~£50–£65 all-in",
        "sizeMm": 44,
        "batteryMah": 361,
        "shiftEst": "~14–18 h tethered",
        "glass": "Gorilla Glass DX+",
        "controls": "Touch bezel + 2 buttons",
        "bezel": "smooth",
        "caseMat": "Aluminium",
        "caseTone": "#A9A597",
        "display": "1.4\" AMOLED",
        "os": "Wear OS 5 / 6",
        "tags": ["budget"],
        "features": [
            "46% larger battery than the 40 mm model at roughly the same used price",
            "Large 1.4-inch screen gives clear targets for gloved radial taps",
            "Built-in Samsung double-press Home binding opens MarshalWatch cleanly",
        ],
        "why": "Cheapest sensible way into the system. If a watch gets knocked or takes a hit on site, replacing a £30–£45 unit does not hurt. Pair it with a £3 TPU bumper and tempered glass protector.",
        "caveat": "Skip the 40 mm Watch 4 for new buys — its smaller 247 mAh cell leaves far less shift headroom.",
    },
    {
        "id": "gw4-classic-46",
        "code": "OPT 02",
        "badge": "Best value",
        "name": "Galaxy Watch 4 Classic (46 mm)",
        "shortName": "Watch 4 Classic",
        "price": "£45–£65",
        "allIn": "~£65–£85 all-in",
        "sizeMm": 46,
        "batteryMah": 361,
        "shiftEst": "~14–18 h tethered",
        "glass": "Recessed Gorilla DX+",
        "controls": "Physical rotating bezel",
        "bezel": "rotating",
        "caseMat": "Stainless steel",
        "caseTone": "#EEE9DD",
        "display": "1.4\" AMOLED",
        "os": "Wear OS 5 / 6",
        "tags": ["budget", "bezel"],
        "features": [
            "Physical rotating bezel works reliably with wet or thick gloves",
            "Raised stainless steel rim naturally shields the glass from BB strikes",
            "Same 361 mAh battery and proven WearTAK compatibility as the 44 mm",
        ],
        "why": "The budget sweet spot for £15–£20 more. You get real physical controls in rain or mud and tougher steel protection around the screen without stepping up to flagship pricing.",
        "caveat": "",
    },
    {
        "id": "gw5-44",
        "code": "OPT 03",
        "badge": "Sapphire step-up",
        "name": "Galaxy Watch 5 (44 mm)",
        "shortName": "Watch 5 (44 mm)",
        "price": "£60–£85",
        "allIn": "~£80–£105 all-in",
        "sizeMm": 44,
        "batteryMah": 410,
        "shiftEst": "~18–22 h tethered",
        "glass": "Sapphire crystal",
        "controls": "Touch bezel + 2 buttons",
        "bezel": "smooth",
        "caseMat": "Aluminium",
        "caseTone": "#B39B70",
        "display": "1.4\" AMOLED",
        "os": "Wear OS 5 / 6",
        "tags": ["sapphire"],
        "features": [
            "Sapphire crystal glass resists scratches and direct knocks far better than Watch 4",
            "410 mAh battery with faster magnetic top-up charging",
            "Newer sensor stack — no Watch 4 skin-temp crash workaround needed in WearTAK",
        ],
        "why": "A clean middle option if you want sapphire glass and extra battery headroom without paying Pro or Classic prices.",
        "caveat": "",
    },
    {
        "id": "gw6-classic-47",
        "code": "OPT 04",
        "badge": "Best all-rounder",
        "name": "Galaxy Watch 6 Classic (47 mm)",
        "shortName": "Watch 6 Classic",
        "price": "£80–£130",
        "allIn": "~£100–£150 all-in",
        "sizeMm": 47,
        "batteryMah": 425,
        "shiftEst": "~18–24 h tethered",
        "glass": "Sapphire crystal",
        "controls": "Physical rotating bezel",
        "bezel": "rotating",
        "caseMat": "Stainless steel",
        "caseTone": "#EEE9DD",
        "display": "1.5\" 2000-nit AMOLED",
        "os": "Wear OS 5 / 6+",
        "tags": ["bezel", "sapphire"],
        "features": [
            "Largest 1.5-inch 2000-nit screen — easy to read in bright direct sunlight",
            "Combines sapphire glass with a full physical rotating steel bezel",
            "Years of Samsung Wear OS updates still ahead",
        ],
        "why": "The best all-round Samsung marshal watch. Bigger radial targets for gloves, sunlight readability, sapphire protection, and physical bezel control in one unit.",
        "caveat": "",
    },
    {
        "id": "gw5-pro-45",
        "code": "OPT 05",
        "badge": "Milsim tank",
        "name": "Galaxy Watch 5 Pro (45 mm)",
        "shortName": "Watch 5 Pro",
        "price": "£90–£130",
        "allIn": "~£110–£150 all-in",
        "sizeMm": 45,
        "batteryMah": 590,
        "shiftEst": "24 h+ tethered",
        "glass": "Deeply recessed sapphire",
        "controls": "Touch bezel + 2 buttons",
        "bezel": "recessed",
        "caseMat": "Titanium",
        "caseTone": "#B39B70",
        "display": "1.4\" AMOLED",
        "os": "Wear OS 5 / 6",
        "tags": ["sapphire", "endurance"],
        "features": [
            "590 mAh battery — over 60% larger than the Watch 4 (44 mm)",
            "Titanium body with a raised lip and recessed sapphire glass",
            "Shrugs off BB hits and rough field handling without an aftermarket bumper",
        ],
        "why": "Built for 24-hour weekend games, lead marshals and control. No rotating bezel, but the titanium + sapphire + 590 mAh combo is hard to beat for endurance.",
        "caveat": "",
    },
    {
        "id": "oneplus-watch-3",
        "code": "OPT 06",
        "badge": "Battery king",
        "name": "OnePlus Watch 3 (46 mm)",
        "shortName": "OnePlus Watch 3",
        "price": "£90–£130",
        "allIn": "~£110–£150 all-in",
        "sizeMm": 46,
        "batteryMah": 631,
        "shiftEst": "Multi-day tethered",
        "glass": "Sapphire crystal",
        "controls": "Rotating crown + button",
        "bezel": "crown",
        "caseMat": "Titanium bezel / steel",
        "caseTone": "#A9A597",
        "display": "1.5\" LTPO AMOLED",
        "os": "Wear OS 5",
        "tags": ["sapphire", "endurance"],
        "features": [
            "631 mAh silicon-carbon battery plus low-power RTOS co-processor",
            "Ships on Wear OS 5 with sapphire glass and titanium bezel",
            "Rotating crown works cleanly with gloves",
        ],
        "why": "Longest battery life of any Wear OS 5 watch if multi-day runtime is your top priority.",
        "caveat": "Note: Samsung Galaxy Watches remain the primary field-tested platform for WearTAK and double-press Home remapping.",
    },
]

ATAK_WATCHES_PAGE = (
    """
  <header class="head">
    <a class="wl-back" href="request.html#comms">&#8592; Back to Comms and ATAK</a>
    <p class="label">Comms and mapping · MarshalWatch</p>
    <h1>Approved ATAK watches</h1>
    <p class="intro">Round Wear OS 5+ watches that run WearTAK and the MarshalWatch glove-friendly launcher. Buy your watch used on eBay UK (Bluetooth-only), then I handle the software install, battery tuning and updates.</p>
  </header>

  <section aria-labelledby="wl-lib-h">
    <div class="wl-bar">
      <div class="wl-filters" id="wl-filters" role="group" aria-label="Filter watches">
        <button type="button" data-filter="all" aria-pressed="true">All (6)</button>
        <button type="button" data-filter="budget" aria-pressed="false">Under £70</button>
        <button type="button" data-filter="bezel" aria-pressed="false">Physical bezel</button>
        <button type="button" data-filter="sapphire" aria-pressed="false">Sapphire glass</button>
        <button type="button" data-filter="endurance" aria-pressed="false">24 h+ battery</button>
      </div>
      <p class="wl-count" id="wl-count" aria-live="polite">6 watches</p>
    </div>

    <h2 id="wl-lib-h" class="hp">Watch library viewer</h2>
    <article class="wl-deck" id="wl-deck" aria-live="polite" style="margin-top:16px">
      <div class="wl-deck-head">
        <span id="wl-code">OPT 01</span>
        <div class="wl-deck-nav">
          <button type="button" class="wl-navbtn" id="wl-prev" aria-label="Previous watch">&#8249; Prev</button>
          <span class="wl-pos" id="wl-pos">1 / 6</span>
          <button type="button" class="wl-navbtn" id="wl-next" aria-label="Next watch">Next &#8250;</button>
        </div>
      </div>
      <div class="wl-deck-body">
        <div class="wl-visual">
          <div class="wl-svg" id="wl-svg"></div>
          <p class="wl-hint">Use Prev / Next, arrow keys or swipe to flick through</p>
        </div>
        <div class="wl-main">
          <div class="wl-headrow">
            <span class="pass" id="wl-badge">Budget pick</span>
            <h3 class="wl-title" id="wl-title">Galaxy Watch 4 (44 mm)</h3>
          </div>
          <div class="wl-pricebar">
            <span class="wl-price" id="wl-price">~£50–£65 all-in</span>
            <span class="wl-fee" id="wl-fee">£30–£45 used watch + £20 setup &amp; updates</span>
          </div>
          <div class="wl-batt">
            <div class="wl-batt-row"><span>Battery capacity</span><b id="wl-batt-val">361 mAh · ~14–18 h tethered</b></div>
            <div class="wl-batt-track"><div class="wl-batt-fill" id="wl-batt-fill" style="width:57%"></div></div>
          </div>
          <dl class="wl-specs" id="wl-specs"></dl>
          <p class="wl-sub">What you get</p>
          <ul class="wl-features" id="wl-features"></ul>
          <p class="wl-sub">Why pick this one</p>
          <p class="wl-why" id="wl-why"></p>
          <p class="wl-caveat" id="wl-caveat" hidden></p>
          <div class="wl-acts">
            <a class="act buy" id="wl-ask" href="request.html#ask-watch-gw4-44">Ask about this watch</a>
            <button type="button" class="act" id="wl-copy">Copy watch link</button>
            <span class="wl-copy-status" id="wl-copy-status" aria-live="polite"></span>
          </div>
        </div>
      </div>
    </article>

    <div class="wl-shelf" id="wl-shelf" role="region" aria-label="All matching watches"></div>
  </section>

  <section class="wl-notes" aria-label="Install package and buying checklist">
    <div class="wl-box">
      <p class="label">Software package · £20 per watch</p>
      <h3>£20 setup and maintenance</h3>
      <p>One-off fee on top of your used watch (you buy the watch direct, zero markup on hardware). Covers full field prep: <b>WearTAK</b> install, <b>MarshalWatch</b> glove-friendly radial launcher and always-on watch face, Watch 4 battery debloat and sensor fix, Android 14–16 background permission grants, <b>OpenTAKServer</b> enrollment and ongoing software updates.</p>
      <div class="acts"><a class="act buy" href="request.html#ask-watch">Enquire about watch setup</a></div>
    </div>
    <div class="wl-box warn">
      <p class="label">Check before bidding on eBay</p>
      <h3>Watches to avoid</h3>
      <p><b>Galaxy Watch 3 / Active 2</b> (Tizen OS, cannot run WearTAK) · <b>TicWatch Pro 3 / 5</b> (stuck on Wear OS 3/4, below API 34) · <b>Pixel Watch</b> (exposed domed glass breaks on BB hits) · <b>Watch 4 40 mm / FE</b> (small 247 mAh battery) · <b>Garmin / Apple Watch</b>. Always buy <b>Bluetooth-only</b>, unlocked (no Google/Samsung FRP lock), with a charging puck.</p>
    </div>
  </section>

  <script type="application/json" id="watches-data">"""
    + json.dumps(WATCHES_CATALOG, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    + """</script>
"""
)

PAGES = [
    ("index.html", TITLE, DESC, HOME),
    ("shop.html", "Airsoft shop | Field Printed", "Airsoft parts printed to order in PETG and carbon-fibre PETG. Order, then pay by PayPal.", SHOP),
    ("request.html", "Custom 3D prints and replacement parts | Field Printed", "Get a quote for a replacement part, an organiser or mount made to fit, or a 3D model you found online. Printed to order and posted across the UK.", REQUEST),
    ("atak-watches.html", "Approved ATAK watches | Field Printed", "Flick through approved used Wear OS 5+ watches for ATAK and MarshalWatch field deployment, with UK prices and specs.", ATAK_WATCHES_PAGE),
    ("minis.html", "Miniatures | Field Printed", "Resin-printed miniatures for tabletop wargames: single figures, units, bits and bases, printed to order.", MINIS),
    ("tools.html", "Tools | Field Printed", "Get a rough price for a 3D-printed part, print a model you found, test the fit first or reorder a part.", TOOLS_PAGE),
    ("fit-slice.html", "Fit-slice first | Field Printed", "Test print of just the part that has to fit, credited to your order. Report how it fits.", fitslice_page()),
] + ([
    ("drawer-baseplates.html", "Drawer baseplates | Field Printed", "Gridfinity-compatible drawer baseplates made to your drawer size, posted flat in tiles. Price it yourself and order.", DRAWER_PAGE),
    ("rack-faceplates.html", "Rack faceplates | Field Printed", "3D-printed 1U and 2U faceplates for 10-inch racks, with cut-outs for a Raspberry Pi, NUC, switch or keystone jacks.", RACK_PAGE),
] if SHOW_MADE_TO_MEASURE else []) + [
    ("jobs.html", "Recent jobs | Field Printed", "Photos of recent 3D-printed jobs: tabletop terrain, Meshtastic cases and airsoft parts.", jobs_html()),
    ("staff.html", "Orders | Field Printed", "Staff sign in.", STAFF),
]

JS_DIR = os.path.join(HERE, "js")


def js(name):
    with open(os.path.join(JS_DIR, name)) as fh:
        return fh.read()


check_projects(os.path.join(HERE, "..", "photos"))
HEAD_JS = "<script>" + js("device.js") + "</script>"
EXTRA_JS = {"request.html": ["quote.js"], "shop.html": ["reorder.js"], "atak-watches.html": ["watches.js"], "drawer-baseplates.html": ["measure.js"], "rack-faceplates.html": ["measure.js"], "fit-slice.html": ["fitslice.js"]}


def page_script(fname):
    return "<script>" + "\n".join(js(n) for n in ["utm.js", "prices.js", "site.js"] + EXTRA_JS.get(fname, [])) + "</script>"
STAFF_SCRIPT = "<script>" + js("staff.js") + "</script>"

# Netlify reads this file from the deploy folder. Works for drag and drop and CLI deploys.
HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/staff
  X-Robots-Tag: noindex, nofollow
  X-Frame-Options: DENY
  Cache-Control: no-store
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'

/staff.html
  X-Robots-Tag: noindex, nofollow
  X-Frame-Options: DENY
  Cache-Control: no-store
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'
"""


def drawer_printing(cells):
    e = PRICES["estimator"]
    petg = [m for m in e["materials"] if m["id"] == "PETG"][0]
    return (cells * D_PRICE["gramsPerCell"] / 1000 * petg["pricePerKg"] * e["filamentMarkup"]
            + cells * D_PRICE["minutesPerCell"] / 60 * petg["hourlyRate"] + e["setupFee"])


def d_fill_range():
    d = D_PRICE
    return "%s&#8211;%s" % (gbp(d["fillBinsMin"]), gbp(d["fillBinsMax"]))


def fill(s):
    s = s.replace("__MTM_JUMP__", '<a href="#mtm">Made to measure</a>' if SHOW_MADE_TO_MEASURE else "")
    s = s.replace("__MTM_SECTION__", SHOP_MTM if SHOW_MADE_TO_MEASURE else "")
    tokens = {"__D_FROM__": gbp(math.ceil(max(PRICES["estimator"]["minimumOrder"], drawer_printing(4)) + D_PRICE["postageLargeLetter"])), "__D_STARTER__": '<span data-price="drawer.starterBins">%s</span>' % gbp(D_PRICE["starterBins"]),
              "__D_FILL__": d_fill_range(), "__R_FROM__": '<span data-price="rack.library1U">%s</span>' % gbp(R_PRICE["library1U"]),
              "__R_1U__": '<span data-price="rack.library1U">%s</span>' % gbp(R_PRICE["library1U"]), "__R_2U__": '<span data-price="rack.library2U">%s</span>' % gbp(R_PRICE["library2U"]), "__R_UNDER__": "%g" % R_PRICE["panelUnderMm"],
              "__LAYERS__": LAYERS_SVG, "__FITSLICE__": fitslice_html(), "__PARTS__": parts_json(),
              "__JOB_COUNT__": str(len(PROJECTS)), "__JOBS_INDEX__": json.dumps({p["id"]: {"t": p["title"], "g": p["group"]} for p in PROJECTS}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}
    for k, v in tokens.items():
        s = s.replace(k, v)
    return (s.replace("__LOGO__", LOGO.replace('<svg ', '<svg class="logo" ', 1))
             .replace("__ICON_FIX__", ICON_FIX).replace("__ICON_KIT__", ICON_KIT)
             .replace("__ICON_DIE__", ICON_DIE).replace("__FONT__", FONT))


FONTS_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
              '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;700&family=Inter:wght@400;500;600;700&display=swap">')

style = fill(STYLE)
footer_html = FOOTER.replace("__MARK_FOOT__", MARK.replace('<svg ', '<svg class="top-mark" ', 1))
sizes = []
for fname, title, desc, content in PAGES:
    staff = fname == "staff.html"
    wrap_cls = "wrap wrap-wide" if staff else ("wrap is-home" if fname == "index.html" else "wrap")
    body = '<main class="%s">\n' % wrap_cls + nav(fname) + fill(content) + footer_html + "</main>\n"
    robots = '<meta name="robots" content="noindex,nofollow">\n' if staff else ""
    page = ("<!doctype html>\n<html lang=\"en-GB\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">\n"
            f"<title>{title}</title>\n<meta name=\"description\" content=\"{desc}\">\n"
            f"<meta property=\"og:title\" content=\"{title}\">\n<meta property=\"og:description\" content=\"{desc}\">\n"
            f"<meta name=\"theme-color\" content=\"#1C1F1D\">\n{robots}"
            f"<link rel=\"icon\" href=\"{FAVICON}\">\n{FONTS_LINK}\n<style>{style}</style>\n{HEAD_JS}\n</head>\n<body>\n"
            f"{body}\n{STAFF_SCRIPT if staff else page_script(fname)}\n</body>\n</html>\n")
    with open(os.path.join(OUT, "site", fname), "w") as fh:
        fh.write(page)
    sizes.append("%s %d KB" % (fname, round(len(page) / 1024)))

with open(os.path.join(OUT, "site", "_headers"), "w") as fh:
    fh.write(HEADERS)
# While made-to-measure is switched off, old links to those pages land on Tools instead of a 404.
with open(os.path.join(OUT, "site", "_redirects"), "w") as fh:
    fh.write("" if SHOW_MADE_TO_MEASURE else "".join(
        "/%s  /tools.html  302\n/%s  /tools.html  302\n" % (p, p[:-5]) for p in ("drawer-baseplates.html", "rack-faceplates.html")))
print("; ".join(sizes))
