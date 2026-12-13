"""Generate the static design-study pages from content.py.

Run from the repo root:  python design-studies/build_studies.py
Output is plain HTML/CSS (plus a few lines of inline JS for the country filter)
under design-studies/<direction>/. Nothing in docs/ or pipeline/ is touched.
"""

from html import escape
from math import log10
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import content as C  # noqa: E402
import map_svg as M  # noqa: E402

ROOT = Path(__file__).parent


def e(value):
    return escape(str(value))


def a(text, url, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{e(url)}">{e(text)}</a>'


def page(title, css, body, lang="en"):
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{css}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{body}
<script>
document.querySelectorAll("[data-filter]").forEach(input => {{
  const list = document.getElementById(input.dataset.filter);
  const out = document.getElementById(input.dataset.filter + "-count");
  const items = [...list.querySelectorAll("[data-name]")];
  input.addEventListener("input", () => {{
    const q = input.value.trim().toLowerCase();
    let shown = 0;
    items.forEach(item => {{
      item.hidden = !item.dataset.name.toLowerCase().includes(q);
      if (!item.hidden) shown++;
    }});
    document.querySelectorAll("[data-map-country]").forEach(node => {{
      node.classList.toggle("dim", !node.dataset.mapCountry.toLowerCase().includes(q));
    }});
    out.textContent = shown
      ? shown + (shown === 1 ? " country shown" : " countries shown")
      : "No country matches. Try Bangladesh, India, Kenya, Nepal, Philippines or Sri Lanka.";
  }});
}});
</script>
</body>
</html>
"""


def nav():
    return "".join(a(label, href) for label, href in C.NAV)


def ai_slot(prompt, *, kind="Image", ratio="16 / 9", cls=""):
    return f"""<figure class="ai-slot {cls}" style="aspect-ratio: {ratio}">
<figcaption><strong class="ai-label">{e(C.AI_LABEL)}</strong>
<span class="ai-kind">{e(kind)} placeholder</span>
<span class="ai-prompt"><b>Generation prompt:</b> {e(prompt)}</span></figcaption>
</figure>"""


def filter_box(list_id, cls=""):
    return f"""<div class="filter {cls}">
<label for="{list_id}-q">Filter countries</label>
<input id="{list_id}-q" type="search" autocomplete="off" data-filter="{list_id}" placeholder="Type a country name">
<output id="{list_id}-count" for="{list_id}-q" aria-live="polite">6 countries shown</output>
</div>"""


TIER_LABELS = (("low", "Under 25% above"), ("mid", "25–59% above"), ("high", "60% or more above"),
               ("none", "No post-law study"))


def map_figure(cls="", **kw):
    """The explorer map with its legend and note, styled by each direction's map_css()."""
    keys = "".join(f'<li><span class="sw" data-tier="{t}"></span>{e(label)}</li>' for t, label in TIER_LABELS)
    return f"""<figure class="atlas {cls}">{M.map_svg(**kw)}
<figcaption><ul class="map-key" aria-label="Map key">{keys}</ul><p>{e(M.MAP_NOTE)}</p></figcaption></figure>"""


def map_css(*, land, coast, low, mid, high, none, ink, halo, font, value_font=None, dot="#fff"):
    """Shared map rules; every direction passes its own colours and type."""
    return f"""
.atlas{{margin:0 0 1.5rem}}
.map{{width:100%;height:auto;display:block}}
.map .land path{{fill:{land};stroke:{coast};stroke-width:.7}}
.map .country path{{stroke:{ink};stroke-width:1}}
.map [data-tier=low] path,.map-key [data-tier=low]{{background:{low};fill:{low}}}
.map [data-tier=mid] path,.map-key [data-tier=mid]{{background:{mid};fill:{mid}}}
.map [data-tier=high] path,.map-key [data-tier=high]{{background:{high};fill:{high}}}
.map [data-tier=none] path,.map-key [data-tier=none]{{background:{none};fill:{none}}}
.map [data-tier=none] path{{stroke-dasharray:4 3}}
.map line{{stroke:{ink};stroke-width:1.3}}
.map circle{{fill:{dot};stroke:{ink};stroke-width:2.2}}
.map text{{font:700 18px {font};fill:{ink};paint-order:stroke;stroke:{halo};stroke-width:6px;stroke-linejoin:round}}
.map text .v{{font:600 14px {value_font or font}}}
.map a{{cursor:pointer}}
.map a:focus{{outline:none}}
.map a:hover path,.map a:focus-visible path{{stroke-width:3.5}}
.map a:focus-visible circle{{r:9}}
.map a:focus-visible text{{text-decoration:underline}}
.map .dim{{opacity:.22}}
.map-key{{list-style:none;padding:0;margin:.6rem 0 .3rem;display:flex;flex-wrap:wrap;gap:.3rem 1.1rem;font-size:.85rem}}
.map-key .sw{{display:inline-block;width:1rem;height:.8rem;margin-right:.4rem;vertical-align:-.05rem;border:1px solid {ink}}}
.map-key [data-tier=none]{{border-style:dashed}}
.atlas figcaption p{{margin:.2rem 0 0;font-size:.85rem;max-width:70ch}}
@media (max-width:640px){{.map text{{font-size:30px;stroke-width:8px}}.map text .v{{font-size:24px}}}}
"""


def latest_text(c):
    latest = c[5]
    if not latest:
        return "No post-law study"
    year, above, n = latest
    return f"{year} · {above}/{n} · {C.pct(above, n)}% above applicable limits"


def sample_table(rows, caption):
    head = ("Brand / manufacturer", "Paint sample", "Purchase / study", "Study team / lab",
            "Lead at purchase", "Label claim", "Source")
    body = []
    for s in rows:
        brand = a(s["brand"], s["brand_href"]) if s["brand_href"] else e(s["brand"])
        claim = a(s["claim"][0], s["claim"][1]) if s["claim"] else "—"
        cells = (
            f"<strong>{brand}</strong>",
            f'One sample · {e(s["colour"])}<span class="sub">{e(s["type"])}</span>',
            f'{e(s["place"])}<span class="sub">{e(s["when"])}</span>',
            f'{e(s["ngo"])}<span class="sub">Lab: {e(s["lab"])}</span>',
            f'<span class="ppm">{e(s["ppm"])}</span><span class="sub">{e(s["status"])}</span>',
            claim,
            a(s["page"], s["url"]),
        )
        tds = "".join(
            f'<td data-label="{e(h)}"{" class=num" if i == 4 else ""}>{c}</td>' for i, (h, c) in enumerate(zip(head, cells))
        )
        body.append(f"<tr>{tds}</tr>")
    ths = "".join(f'<th scope="col">{e(h)}</th>' for h in head)
    return f"""<div class="table-wrap" role="region" aria-label="{e(caption)}" tabindex="0"><table>
<caption>{e(caption)}</caption><thead><tr>{ths}</tr></thead><tbody>{"".join(body)}</tbody></table></div>"""


H, PH, B = C.HERO, C.PH, C.BRAND
SAMPLE_CAPTION = "Philippines 2023 named brand records with samples above 90 ppm"
BRAND_CAPTION = "All Sinag Paint Aerosol samples in the ledger"


def log_pos(ppm, lo=1, hi=6):
    return 100 * (log10(ppm) - lo) / (hi - lo)


# ---------------------------------------------------------------- dossier

DOSSIER_CSS = """
:root{--desk:#d6c7a1;--sheet:#fcfaf4;--ink:#1d2430;--muted:#4a4f57;--stamp:#a3261f;--carbon:#284b7a;--rule:#b9ae92;--hi:#f6e27a;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;--type:"American Typewriter","Courier New",Courier,monospace}
*{box-sizing:border-box}
html{background:var(--desk);color:var(--ink);font:1.0625rem/1.6 var(--serif)}
body{margin:0;background:var(--desk) radial-gradient(circle at 20% 10%,#e2d5b2 0,transparent 60%)}
a{color:var(--carbon);text-underline-offset:.18em}
a:hover{color:var(--stamp)}
:focus-visible{outline:3px solid var(--stamp);outline-offset:3px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:#fff;padding:.5rem 1rem;z-index:9}
.skip:focus{left:1rem}
.wrap{max-width:1180px;margin:0 auto;padding:0 1.5rem}
header.top{padding:1.1rem 0}
header.top .wrap{display:flex;gap:1rem 2rem;align-items:baseline;justify-content:space-between;flex-wrap:wrap}
.wordmark{font-weight:700;font-size:1.35rem;color:var(--ink);text-decoration:none;letter-spacing:-.01em}
.wordmark small{display:block;font:500 .78rem var(--type);color:var(--muted);letter-spacing:0}
header nav{display:flex;flex-wrap:wrap;gap:.2rem 1rem;font:600 .86rem var(--type)}
header nav a{color:var(--ink);text-decoration:none;padding:.2rem 0;border-bottom:2px solid transparent}
header nav a:hover{border-color:var(--stamp);color:var(--ink)}
.sheet{background:var(--sheet);box-shadow:0 1px 0 #0000001a,0 10px 24px -12px #3b2e0e66;padding:clamp(1.25rem,3vw,2.5rem);position:relative}
.typed{font-family:var(--type);font-weight:600}
.stamp{display:inline-block;font:700 .82rem/1 var(--type);text-transform:uppercase;letter-spacing:.08em;color:var(--stamp);border:2.5px solid currentColor;border-radius:4px;padding:.4rem .55rem .32rem;transform:rotate(-3deg);mix-blend-mode:multiply;white-space:nowrap}
.stamp.alt{transform:rotate(2deg);color:var(--carbon)}
a.stamp{text-decoration:none}
.hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:2rem;align-items:start;padding:1rem 0 2.5rem}
.kicker{font:600 .9rem var(--type);color:var(--muted);margin:0 0 1rem}
h1{font-weight:700;font-size:clamp(2.3rem,5vw,4.1rem);line-height:1.02;letter-spacing:-.02em;margin:0 0 1.2rem;max-width:12ch}
.deck{font-size:1.3rem;line-height:1.45;margin:0 0 1.6rem;max-width:34ch}
.hook{list-style:none;padding:0;margin:0 0 1.8rem;border-top:1px solid var(--rule)}
.hook li{display:grid;grid-template-columns:8.5rem 1fr;gap:1rem;padding:.9rem 0;border-bottom:1px solid var(--rule);align-items:start}
.hook p{margin:0;max-width:52ch}
.button{display:inline-block;background:var(--ink);color:var(--sheet);padding:.75rem 1.2rem;font:700 .95rem var(--type);text-decoration:none}
.button:hover{background:var(--stamp);color:#fff}
.exhibit{margin:0}
.pdf{background:#fff;border:1px solid #cfc6ad;padding:1.2rem 1.2rem 1.6rem;box-shadow:6px 8px 0 -2px #b9ae9255;position:relative;transform:rotate(.6deg)}
.pdf-head{display:flex;justify-content:space-between;font:600 .78rem var(--type);color:var(--muted);border-bottom:1px solid #ddd;padding-bottom:.5rem;margin-bottom:.8rem}
.pdf .line{height:.55rem;background:#e6e3dc;margin:.55rem 0;border-radius:2px}
.pdf .line.s{width:62%}.pdf .line.m{width:80%}
.pdf .row{display:grid;grid-template-columns:1.6fr .8fr .6fr .8fr 1fr;gap:.4rem;font:600 .8rem/1.3 var(--type);padding:.45rem .35rem;margin:.6rem -.35rem;background:linear-gradient(transparent 8%,var(--hi) 8%,var(--hi) 92%,transparent 92%)}
.pdf .row b{font-size:.95rem}
.pdf .rowhead{display:grid;grid-template-columns:1.6fr .8fr .6fr .8fr 1fr;gap:.4rem;font:600 .7rem var(--type);color:var(--muted)}
.pdf .stamps{position:absolute;right:1rem;bottom:-1.1rem;display:flex;gap:.6rem}
.pdf .stamps .stamp{background:#fcfaf4e6}
.exhibit figcaption{margin-top:2.2rem}
.count{font-size:2.6rem;font-weight:700;line-height:1;display:block;margin:.3rem 0}
.tally{display:grid;grid-template-columns:repeat(23,1fr);gap:3px;margin:1rem 0;max-width:30rem}
.tally span{aspect-ratio:1;border:1.5px solid var(--ink)}
.tally .x{background:linear-gradient(45deg,transparent 43%,var(--stamp) 43%,var(--stamp) 57%,transparent 57%),linear-gradient(-45deg,transparent 43%,var(--stamp) 43%,var(--stamp) 57%,transparent 57%);border-color:var(--stamp)}
.tally .q{border-style:dotted;border-color:var(--muted)}
.keys{display:flex;gap:1.2rem;flex-wrap:wrap;font:600 .8rem var(--type);color:var(--muted)}
.keys span::before{content:"";display:inline-block;width:.8rem;height:.8rem;margin-right:.35rem;vertical-align:-.1rem;border:1.5px solid var(--stamp)}
.keys .k2::before{border:1.5px dotted var(--muted)}
.ai-slot{margin:0;background:repeating-linear-gradient(135deg,#efe7d2 0 14px,#e8dfc6 14px 28px);border:2px dashed var(--muted);display:flex;align-items:flex-end;padding:1.2rem;position:relative}
.ai-slot::before{content:"";position:absolute;top:-14px;left:2rem;width:18px;height:46px;border:3px solid #7d7d7d;border-radius:9px;border-bottom-color:transparent}
.ai-slot figcaption{background:var(--sheet);padding:.9rem 1rem;max-width:46rem;font-size:.95rem;line-height:1.5}
.ai-label{display:block;font-family:var(--type);color:var(--stamp)}
.ai-kind{display:block;font:600 .8rem var(--type);color:var(--muted)}
.ai-prompt{display:block;margin-top:.3rem}
section{padding:2.5rem 0}
h2{font-size:clamp(1.7rem,3vw,2.4rem);line-height:1.1;margin:0 0 .5rem;letter-spacing:-.01em}
.intro{max-width:62ch;margin:0 0 1.5rem}
.folders{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.6rem;margin-top:2.2rem}
.folder{background:#ead9a8;padding:1.4rem 1.3rem 1.3rem;position:relative;border-radius:0 6px 6px 6px;box-shadow:0 8px 18px -12px #3b2e0e88;display:flex;flex-direction:column}
.folder h3{position:absolute;top:-1.9rem;left:0;margin:0;background:#ead9a8;padding:.45rem 1rem .2rem;border-radius:6px 6px 0 0;font:700 .95rem var(--type)}
.folder .big{font-size:2.6rem;font-weight:700;line-height:1}
.folder .big small{display:block;font:600 .85rem/1.4 var(--type);color:var(--ink);margin-top:.3rem}
.folder p{flex:1;font-size:.98rem}
.folder a{font:700 .9rem var(--type);color:var(--ink)}
.filter{display:flex;flex-wrap:wrap;gap:.5rem 1rem;align-items:center;margin:0 0 1.4rem}
.filter label{font:700 .9rem var(--type)}
.filter input{font:1rem var(--type);padding:.55rem .7rem;border:2px solid var(--ink);background:var(--sheet);color:var(--ink);min-width:16rem}
.filter output{font:600 .85rem var(--type);color:var(--muted)}
.cards{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(17rem,1fr));gap:1.4rem}
.card{background-color:#fffdf7;background-image:linear-gradient(#fffdf7 2.6rem,transparent 2.6rem),repeating-linear-gradient(transparent 0 1.6rem,#c5d5ea 1.6rem calc(1.6rem + 1px));border-top:2px solid #d45a5a;padding:.6rem 1.1rem 1rem;box-shadow:0 6px 14px -10px #3b2e0e99;position:relative;line-height:1.6rem}
.card h3{margin:0 0 .5rem;font-size:1.45rem;line-height:2rem}
.card .stamp{margin:0 0 .7rem;font-size:.74rem}
.card dl{margin:0;font:600 .86rem/1.6rem var(--type)}
.card dt{color:var(--muted);font-weight:500}
.card dd{margin:0 0 0}
.card a{font:700 .86rem var(--type)}
.notice{border-left:4px solid var(--stamp);padding:.6rem 1rem;background:#fff;max-width:62ch}
footer{padding:2rem 0 3rem;font:600 .85rem var(--type)}
footer .wrap{display:flex;gap:1.5rem;flex-wrap:wrap}
.back{font:700 .9rem var(--type)}
.case-head{display:flex;flex-wrap:wrap;gap:1rem 2rem;align-items:center;justify-content:space-between;border-bottom:2px solid var(--ink);padding-bottom:1rem;margin-bottom:1.4rem}
.case-head h2{margin:0}
.case-head h2 small{font:600 1rem var(--type);color:var(--muted);margin-left:.6rem}
.ruler{position:relative;height:5.2rem;margin:1rem 0 2rem;border-bottom:2px solid var(--ink)}
.ruler .tick{position:absolute;bottom:-.45rem;width:2px;height:.9rem;background:var(--ink)}
.ruler .yr{position:absolute;bottom:-1.9rem;transform:translateX(-50%);font:600 .78rem var(--type);color:var(--muted)}
.ruler .pin{position:absolute;bottom:.7rem;transform:translateX(-.6rem)}
.ruler .pin.end{transform:translateX(calc(-100% + .6rem))}
details{margin:1rem 0}
summary{cursor:pointer;font:700 .92rem var(--type)}
details p{max-width:70ch;font-size:.97rem}
.study{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1rem 2rem;align-items:end;border-top:1px solid var(--rule);padding-top:1.2rem}
.study .big{font-size:3.4rem;font-weight:700;line-height:1}
.study .big span{display:block;font:600 .9rem var(--type);color:var(--muted)}
.tally.nine{grid-template-columns:repeat(9,2.2rem);max-width:none}
.sub{display:block;font-size:.85em;color:var(--muted)}
.table-wrap{overflow-x:auto;margin:1rem 0}
table{border-collapse:collapse;width:100%;font:600 .84rem/1.45 var(--type)}
caption{text-align:left;font:700 .9rem var(--type);padding:.4rem 0}
th{text-align:left;border-bottom:2px solid var(--ink);padding:.5rem .6rem;font-weight:700;vertical-align:bottom}
td{border-bottom:1px solid var(--rule);padding:.6rem;vertical-align:top}
td .sub{font-weight:500}
td.num .ppm{font:700 1.1rem var(--serif)}
.exhibits{list-style:none;padding:0;margin:1.5rem 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.5rem}
.ex{background:#fff;border:1px solid #d9d0b8;padding:1.2rem;position:relative}
.ex .chip{display:inline-block;width:2.2rem;height:2.2rem;border:1px solid #0003;vertical-align:middle;margin-right:.6rem}
.ex .ppm{font-size:2.6rem;font-weight:700;line-height:1;display:block;margin:.7rem 0 .2rem}
.ex dl{display:grid;grid-template-columns:auto 1fr;gap:.2rem .8rem;font:600 .82rem var(--type);margin:.8rem 0 0}
.ex dt{color:var(--muted);font-weight:500}.ex dd{margin:0}
.ex .stamp{margin:0 0 .8rem}
.two{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.7fr);gap:2rem;align-items:start}
@media (max-width:900px){.hero,.two{grid-template-columns:1fr}.folders{grid-template-columns:1fr;gap:2.8rem}.exhibits{grid-template-columns:1fr}}
@media (max-width:640px){
 .hook li{grid-template-columns:1fr;gap:.5rem}.hook .stamp{justify-self:start}
 .pdf .row,.pdf .rowhead{grid-template-columns:1fr 1fr}
 .tally{grid-template-columns:repeat(12,1fr)}.tally.nine{grid-template-columns:repeat(9,1fr)}
 .filter input{min-width:0;width:100%}
 table,thead,tbody,tr,td,caption{display:block}thead{position:absolute;left:-9999px}
 tr{border-bottom:2px solid var(--ink);padding:.4rem 0}td{border:0;padding:.3rem 0;display:grid;grid-template-columns:8.5rem 1fr;gap:.6rem}
 td::before{content:attr(data-label);color:var(--muted);font-weight:500}
 .study{grid-template-columns:1fr}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""


def dossier_header():
    return f"""<header class="top"><div class="wrap">
<a class="wordmark" href="index.html">Lead Paint Ledger<small>Dated lab results from NGO paint studies</small></a>
<nav aria-label="Main">{nav()}</nav></div></header>"""


def dossier_footer():
    return f"""<footer><div class="wrap">{a("Download samples · CSV", C.DOCS + "samples.csv")}{a("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>"""


def tally(above, unresolved, cls=""):
    cells = '<span class="x"></span>' * above + '<span class="q"></span>' * unresolved
    return f'<div class="tally {cls}" aria-hidden="true">{cells}</div>'


def dossier_home():
    hooks = f"""<ol class="hook">
<li><span class="stamp">Year-end 2020</span><p>{e(H["unep"])} {a(*H["unep_link"])}</p></li>
<li><span class="stamp alt">16 Jan 2024</span><p>{e(H["who"])} {a(*H["who_link"])}</p></li></ol>"""
    folders = "".join(f"""<article class="folder"><h3>{e(x["title"])}</h3>
<p class="big">{e(x["figure"])}<small>{e(x["figure_label"])}</small></p>
<p>{e(x["text"])}</p>{a(x["action"], x["href"])}</article>""" for x in C.ENTRIES)
    cards = "".join(f"""<li class="card" data-name="{e(c[0])}"><h3>{e(c[0])}</h3>
<span class="stamp">{e("Effective " + c[2])}</span>
<dl><dt>Household standard</dt><dd>{c[1]} ppm</dd>
<dt>In this ledger</dt><dd>{c[3]} report{"s" if c[3] != 1 else ""} · {c[4]} physical samples</dd>
<dt>Latest post-law study</dt><dd>{e(latest_text(c))}</dd></dl>
{a("Open " + c[0] + " ledger", C.DOCS + "index.html#" + C.country_slug(c[0]))}</li>""" for c in C.COUNTRIES)
    main = f"""{dossier_header()}
<main id="main">
<div class="wrap">
<section class="hero" aria-labelledby="h1">
<div class="sheet">
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
{hooks}
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<figure class="exhibit">
<div class="pdf" role="img" aria-label="Excerpt styled as page 30 of the 2023 EcoWaste Coalition report, highlighting the yellow Sinag Paint Aerosol sample: Lead Free label, 78,000 ppm.">
<div class="pdf-head"><span>EcoWaste Coalition with IPEN, 2023</span><span>PDF p. 30</span></div>
<div class="line"></div><div class="line m"></div><div class="line s"></div>
<div class="rowhead"><span>Brand</span><span>Colour</span><span>Type</span><span>Label</span><span>Lead, ppm</span></div>
<div class="line"></div>
<div class="row"><span>Sinag Paint Aerosol</span><span>Yellow</span><span>spray</span><span>Lead Free</span><b>78,000</b></div>
<div class="line m"></div><div class="line"></div><div class="line s"></div>
<div class="stamps"><span class="stamp alt">Mfg May 2022</span><span class="stamp">Bought 2023</span></div>
</div>
<figcaption>
<p class="typed">{e(H["spot_kicker"])}</p>
<strong class="count">{e(H["spot_count"])}</strong><p>{e(H["spot_count_text"])}</p>
{tally(H["spot_above"], H["spot_unresolved"])}
<p class="keys"><span>Confirmed above 90 ppm</span><span class="k2">Unresolved</span></p>
<p>{e(H["spot_note"])}</p>
<p class="typed">{a(*H["spot_link"])}</p>
</figcaption></figure>
</section>
{ai_slot("Documentary photograph, overhead view of a worn manila evidence folder open on a wooden desk, a single unlabelled yellow aerosol paint can lying beside printed lab-report pages with blurred unreadable tables, a red rubber date stamp and ink pad, soft afternoon window light, muted paper tones, shallow depth of field, no logos, no readable text, no people.", ratio="21 / 8")}
<section aria-labelledby="go">
<h2 id="go">Start with the evidence</h2>
<div class="folders">{folders}</div>
</section>
<section id="explore" aria-labelledby="ex">
<h2 id="ex">Explore by country</h2>
<p class="intro">{e(C.EXPLORE_INTRO)}</p>
{filter_box("countries")}
{map_figure("sheet")}
<ul class="cards" id="countries">{cards}</ul>
<p>{a("Open the Philippines case file and a brand page", "philippines.html", "button")}</p>
</section>
</div>
</main>
{dossier_footer()}"""
    return page("Lead Paint Ledger · Evidence dossier", "style.css", main)


def dossier_detail():
    span0, span1 = 2016, 2024
    pos = lambda y: 100 * (y - span0) / (span1 - span0)  # noqa: E731
    ticks = "".join(f'<span class="tick" style="left:{pos(y)}%"></span><span class="yr" style="left:{pos(y)}%">{y}</span>' for y in range(2017, 2024))
    exhibits = "".join(f"""<li class="ex"><span class="stamp">{e(s["status"])}</span>
<p class="typed"><span class="chip" style="background:{"#2f7d46" if s["colour"] == "Green" else "#f2c230"}" aria-hidden="true"></span>One sample · {e(s["colour"])} · {e(s["type"])}</p>
<span class="ppm">{e(s["ppm"])}</span>
<dl><dt>Label claim</dt><dd>“{a(*s["claim"])}”</dd>
<dt>Purchase / study</dt><dd>{e(s["place"])} · {e(s["when"])}</dd>
<dt>Study team</dt><dd>{e(s["ngo"])}</dd><dt>Lab</dt><dd>{e(s["lab"])}</dd>
<dt>Source</dt><dd>{a(s["page"], s["url"])}</dd></dl></li>""" for s in C.BRAND_SAMPLES)
    main = f"""{dossier_header()}
<main id="main"><div class="wrap">
<p class="back">{a("← Back to the overview", "index.html")}</p>
<section aria-labelledby="tl">
<h1 id="tl" style="font-size:clamp(2rem,4vw,3rem);max-width:none">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article class="sheet" id="philippines" aria-labelledby="ph">
<div class="case-head"><h2 id="ph">{e(PH["country"])} <small>{e(PH["limit"])}</small></h2>
<a class="stamp" href="{e(PH["law_url"])}">{e(PH["effective"])}</a></div>
<div class="ruler" role="img" aria-label="Timeline: limit effective 1 January 2017; 2023 study samples bought May to July 2023.">
{ticks}
<span class="pin" style="left:{pos(2017)}%"><span class="stamp">Law · 1 Jan 2017</span></span>
<span class="pin end" style="left:{pos(2023.45)}%"><span class="stamp alt">Bought May–Jul 2023</span></span>
</div>
<details><summary>Legal &amp; regulatory context</summary><p>{e(PH["context"])}</p></details>
<div class="study">
<div><p class="typed">{a(PH["study"], PH["study_url"])} · {e(PH["purchase"])} · <span class="stamp">{e(PH["phase"])}</span></p>
{tally(PH["above"], PH["unresolved"], "nine")}
<p class="keys"><span>Measured above</span><span class="k2">Unresolved</span></p>
<p class="sub">{e(PH["counts"])}</p>
<p class="sub">{e(PH["binding"])}</p></div>
<p class="big">{PH["above"]}/{PH["n"]}<span>{e(PH["total_text"])}</span></p>
</div>
<details open><summary>{e(PH["brands_summary"])}</summary>{sample_table(C.PH_SAMPLES, SAMPLE_CAPTION)}</details>
</article>
</section>
<section aria-labelledby="brand">
<div class="two">
<article class="sheet">
<p class="typed">Brand file</p>
<h2 id="brand">{e(B["name"])}</h2>
<p class="sub typed">{e(B["scope"])}</p>
<p>{e(B["summary"])}</p>
<p class="notice">{e(C.NOTICE)}</p>
<ul class="exhibits">{exhibits}</ul>
<p class="sub">{e(B["footnote"])}</p>
<p class="typed">{a("Open the live brand page", B["live"])}</p>
</article>
{ai_slot("Photograph of a small hardware-store shelf in a tropical city, a row of plain unbranded aerosol paint cans in yellow and green with blank white labels, one can slightly dented, dust and price-tag shadows, natural light, shallow depth of field, no logos, no readable text, no people.", ratio="3 / 4")}
</div>
</section>
</div></main>
{dossier_footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Evidence dossier", "style.css", main)


# ---------------------------------------------------------------- lab report

LAB_CSS = """
:root{--bg:#eceef1;--panel:#fff;--ink:#15171a;--muted:#4b525b;--rule:#c8cdd3;--grid:#e4e7eb;--pb:#f5b700;--pb-soft:#fde9a6;
--sans:system-ui,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--mono:ui-monospace,"Cascadia Mono","SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);font:400 .95rem/1.5 var(--sans)}
body{margin:0}
a{color:var(--ink);text-decoration-thickness:1px;text-underline-offset:.2em}
a:hover{text-decoration-thickness:2px;background:var(--pb-soft)}
:focus-visible{outline:3px solid var(--ink);outline-offset:2px;box-shadow:0 0 0 6px var(--pb)}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:#fff;padding:.5rem 1rem;z-index:9}
.skip:focus{left:1rem}
.num,.mono,.ppm{font-family:var(--mono);font-variant-numeric:tabular-nums}
.hazard{height:6px;background:repeating-linear-gradient(-45deg,var(--pb) 0 10px,var(--ink) 10px 20px)}
.wrap{max-width:1240px;margin:0 auto;padding:0 1.25rem}
header.top{background:var(--panel);border-bottom:1px solid var(--rule)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;padding-top:.7rem;padding-bottom:.7rem}
.wordmark{display:flex;align-items:center;gap:.7rem;text-decoration:none;font-weight:650;font-size:1.05rem}
.wordmark:hover{background:none}
.pb{display:grid;place-items:center;width:2.6rem;height:2.6rem;border:2px solid var(--ink);position:relative;font:700 1.15rem var(--sans);background:var(--pb)}
.pb small{position:absolute;top:1px;left:3px;font:600 .55rem var(--mono)}
header nav{display:flex;flex-wrap:wrap;gap:.1rem}
header nav a{text-decoration:none;font-size:.85rem;padding:.35rem .6rem;border:1px solid transparent}
header nav a:hover{border-color:var(--rule);background:var(--grid)}
.panel{background:var(--panel);border:1px solid var(--rule);padding:1.25rem}
.grid{display:grid;gap:1rem}
.hero{grid-template-columns:minmax(0,7fr) minmax(0,5fr);padding:1.25rem 0}
.label{font:600 .75rem var(--mono);color:var(--muted);margin:0 0 .4rem}
h1{font-size:clamp(2rem,4.2vw,3.4rem);line-height:1.05;letter-spacing:-.025em;font-weight:700;margin:.2rem 0 1rem;max-width:16ch}
.deck{font-size:1.2rem;line-height:1.45;max-width:46ch;margin:0 0 1.2rem}
.refs{border-top:1px solid var(--rule);margin:0;padding:0;list-style:none}
.refs li{display:grid;grid-template-columns:6.5rem 1fr;gap:1rem;padding:.7rem 0;border-bottom:1px solid var(--grid)}
.refs .date{font:600 .85rem var(--mono)}
.refs p{margin:0;max-width:60ch}
.button{display:inline-block;margin-top:1.2rem;background:var(--ink);color:#fff;text-decoration:none;padding:.65rem 1rem;font-weight:600}
.button:hover{background:#000;color:var(--pb)}
.spec h2{font-size:.95rem;margin:0 0 .8rem;display:flex;justify-content:space-between;gap:1rem;border-bottom:2px solid var(--ink);padding-bottom:.5rem}
.spec dl{display:grid;grid-template-columns:7.5rem 1fr;margin:0;font-size:.88rem}
.spec dt,.spec dd{margin:0;padding:.32rem 0;border-bottom:1px solid var(--grid)}
.spec dt{color:var(--muted)}
.readout{display:flex;align-items:baseline;gap:.5rem;margin:1rem 0 .3rem}
.readout b{font:700 clamp(2.8rem,6vw,4.4rem)/1 var(--mono);letter-spacing:-.04em}
.readout span{font:600 1rem var(--mono)}
.meter{position:relative;height:2.6rem;margin:1.6rem 0 2rem}
.meter .track{position:absolute;inset:.9rem 0 .9rem 0;background:var(--grid);border:1px solid var(--rule)}
.meter .fill{position:absolute;top:.9rem;bottom:.9rem;left:0;background:var(--pb);border:1px solid var(--ink)}
.meter .mark{position:absolute;top:0;bottom:0;width:0;border-left:2px dashed var(--ink)}
.meter .mark span{position:absolute;top:-1.2rem;left:4px;font:600 .72rem var(--mono);white-space:nowrap}
.meter .tick{position:absolute;bottom:-1.25rem;transform:translateX(-50%);font:500 .7rem var(--mono);color:var(--muted)}
.cells{display:grid;grid-template-columns:repeat(23,1fr);gap:2px;margin:.6rem 0}
.cells span{aspect-ratio:1;background:repeating-linear-gradient(-45deg,#d3d7dc 0 2px,#fff 2px 4px);border:1px solid var(--rule)}
.cells .a{background:var(--pb);border-color:var(--ink)}
.legend{display:flex;gap:1rem;flex-wrap:wrap;font:500 .78rem var(--mono);color:var(--muted)}
.legend span::before{content:"";display:inline-block;width:.75rem;height:.75rem;margin-right:.35rem;vertical-align:-.1rem;background:var(--pb);border:1px solid var(--ink)}
.legend .u::before{background:repeating-linear-gradient(-45deg,#d3d7dc 0 2px,#fff 2px 4px);border-color:var(--rule)}
.legend .b::before{background:#fff;border-color:var(--muted)}
.ai-slot{margin:0;border:1px dashed var(--muted);background:linear-gradient(var(--grid) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(90deg,var(--grid) 1px,#f8f9fa 1px) 0 0/24px 24px;display:flex;align-items:flex-end;padding:1rem}
.ai-slot figcaption{background:var(--panel);border-left:6px solid var(--pb);padding:.8rem 1rem;max-width:56rem;font-size:.88rem}
.ai-label{display:block;font-size:.95rem}
.ai-kind{display:block;font:500 .75rem var(--mono);color:var(--muted);margin:.15rem 0 .35rem}
.ai-prompt{display:block}
section{padding:1rem 0}
h2.section{font-size:1.35rem;letter-spacing:-.01em;margin:1.2rem 0 .3rem}
.intro{color:var(--muted);max-width:72ch;margin:0 0 1rem}
.modules{grid-template-columns:repeat(3,minmax(0,1fr))}
.module{display:flex;flex-direction:column}
.module h3{margin:0 0 .6rem;font-size:1rem}
.module .fig{font:700 2.6rem/1 var(--mono);letter-spacing:-.03em}
.module .figl{font-size:.82rem;color:var(--muted);margin:.25rem 0 .8rem}
.module p{flex:1;margin:0 0 1rem;font-size:.9rem}
.module a{font-weight:600}
.filter{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;margin-bottom:.8rem}
.filter label{font-weight:600;font-size:.88rem}
.filter input{font:.95rem var(--mono);padding:.5rem .6rem;border:1px solid var(--ink);min-width:16rem;background:#fff;color:var(--ink)}
.filter output{font:500 .8rem var(--mono);color:var(--muted)}
.table-wrap{overflow-x:auto;background:var(--panel);border:1px solid var(--rule)}
table{border-collapse:collapse;width:100%;font-size:.86rem}
caption{text-align:left;font-weight:600;padding:.6rem .8rem;border-bottom:1px solid var(--rule)}
th{text-align:left;font:600 .74rem var(--mono);color:var(--muted);padding:.55rem .8rem;border-bottom:2px solid var(--ink);white-space:nowrap;vertical-align:bottom}
td{padding:.55rem .8rem;border-bottom:1px solid var(--grid);vertical-align:top}
tbody th{font:600 .92rem var(--sans);color:var(--ink);vertical-align:top;border-bottom:1px solid var(--grid);white-space:normal}
td.num,th.num{text-align:right}
tbody tr:hover{background:#fafbfc}
.sub{display:block;color:var(--muted);font-size:.8rem}
td.num .ppm{font-weight:700;font-size:1rem}
.bar{display:flex;align-items:center;gap:.5rem;min-width:11rem}
.bar i{display:block;height:.8rem;flex:1;background:var(--grid);border:1px solid var(--rule);position:relative}
.bar i b{position:absolute;inset:0 auto 0 0;background:var(--pb);border-right:1px solid var(--ink)}
.notice{border:2px solid var(--ink);padding:.6rem .9rem;background:#fff;position:relative;padding-left:2.2rem;max-width:72ch}
.notice::before{content:"";position:absolute;left:0;top:0;bottom:0;width:1.2rem;background:repeating-linear-gradient(-45deg,var(--pb) 0 6px,var(--ink) 6px 12px)}
footer{border-top:1px solid var(--rule);background:var(--panel);margin-top:2rem}
footer .wrap{display:flex;gap:1.5rem;padding-top:1rem;padding-bottom:1rem;font-size:.85rem}
.report-head{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));border:1px solid var(--rule);margin:.8rem 0}
.report-head div{padding:.55rem .7rem;border-right:1px solid var(--grid)}
.report-head div:last-child{border-right:0}
.report-head dt{font:500 .7rem var(--mono);color:var(--muted)}
.report-head dd{margin:0;font-weight:600}
.composition{display:grid;grid-template-columns:repeat(9,1fr);gap:3px;height:2.2rem;margin:.8rem 0 .4rem}
.composition span{background:repeating-linear-gradient(-45deg,#d3d7dc 0 3px,#fff 3px 6px);border:1px solid var(--rule)}
.composition .a{background:var(--pb);border-color:var(--ink)}
.counts{grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border:1px solid var(--rule);margin:.8rem 0}
.counts div{padding:.6rem .8rem;border-right:1px solid var(--grid)}
.counts div:last-child{border-right:0}
.counts b{display:block;font:700 1.8rem/1 var(--mono)}
.counts span{font-size:.78rem;color:var(--muted)}
.counts .hot{background:var(--pb-soft)}
details{margin:.8rem 0}
summary{cursor:pointer;font-weight:600}
details p{max-width:80ch}
.total{font:700 3rem/1 var(--mono);letter-spacing:-.04em}
.split{grid-template-columns:minmax(0,8fr) minmax(0,4fr)}
@media (max-width:900px){.hero,.modules,.split{grid-template-columns:1fr}.report-head{grid-template-columns:repeat(3,1fr)}.report-head div{border-bottom:1px solid var(--grid)}}
@media (max-width:640px){
 .refs li{grid-template-columns:1fr;gap:.2rem}
 .cells{grid-template-columns:repeat(12,1fr)}
 .counts{grid-template-columns:repeat(2,1fr)}.report-head{grid-template-columns:1fr 1fr}
 .filter input{min-width:0;width:100%}
 table,thead,tbody,tr,td,caption{display:block}thead{position:absolute;left:-9999px}
 tr{border-bottom:2px solid var(--ink);padding:.3rem 0}td{border:0;padding:.25rem .8rem;display:grid;grid-template-columns:8rem 1fr;gap:.5rem;text-align:left!important}
 td::before{content:attr(data-label);font:500 .72rem var(--mono);color:var(--muted)}
 tbody th{display:block;padding:.4rem .8rem;border:0}
}
"""


def lab_header():
    return f"""<div class="hazard" aria-hidden="true"></div>
<header class="top"><div class="wrap">
<a class="wordmark" href="index.html"><span class="pb" aria-hidden="true"><small>82</small>Pb</span>Lead Paint Ledger</a>
<nav aria-label="Main">{nav()}</nav></div></header>"""


def lab_footer():
    return f"""<footer><div class="wrap">{a("Download samples · CSV", C.DOCS + "samples.csv")}{a("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>"""


def lab_home():
    limit, result = log_pos(90), log_pos(78000)
    ticks = "".join(f'<span class="tick" style="left:{log_pos(v)}%">{lbl}</span>' for v, lbl in
                    ((10, "10"), (100, "100"), (1000, "1k"), (10000, "10k"), (100000, "100k"), (1000000, "1M")))
    cells = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    modules = "".join(f"""<article class="panel module"><h3>{e(x["title"])}</h3>
<span class="fig">{e(x["figure"])}</span><span class="figl">{e(x["figure_label"])}</span>
<p>{e(x["text"])}</p>{a(x["action"], x["href"])}</article>""" for x in C.ENTRIES)
    rows = []
    for c in C.COUNTRIES:
        latest = c[5]
        bar = (f'<div class="bar"><i><b style="width:{C.pct(latest[1], latest[2])}%"></b></i><span class="mono">{C.pct(latest[1], latest[2])}%</span></div>'
               if latest else '<span class="sub">—</span>')
        latest_cell = (f'<span class="mono">{latest[0]} · {latest[1]}/{latest[2]}</span><span class="sub">above applicable limits</span>'
                       if latest else "No post-law study")
        rows.append(f"""<tr data-name="{e(c[0])}"><th scope="row" data-label="Country">{a(c[0], C.DOCS + "index.html#" + C.country_slug(c[0]))}</th>
<td class="num" data-label="Household limit">{c[1]} ppm</td><td data-label="Effective">{e(c[2])}</td>
<td class="num" data-label="Reports">{c[3]}</td><td class="num" data-label="Physical samples">{c[4]}</td>
<td data-label="Latest post-law study">{latest_cell}</td><td data-label="Share above">{bar}</td></tr>""")
    heads = ("Country", "Household limit", "Effective", "Reports", "Physical samples", "Latest post-law study", "Share above")
    ths = "".join(f'<th scope="col"{" class=num" if h in ("Household limit", "Reports", "Physical samples") else ""}>{h}</th>' for h in heads)
    main = f"""{lab_header()}
<main id="main"><div class="wrap">
<section class="grid hero" aria-labelledby="h1">
<div class="panel">
<p class="label">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
<ol class="refs">
<li><span class="date">Year-end 2020</span><p>{e(H["unep"])} {a(*H["unep_link"])}</p></li>
<li><span class="date">16 Jan 2024</span><p>{e(H["who"])} {a(*H["who_link"])}</p></li></ol>
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<div class="panel spec">
<h2><span>Sample PH-36</span><span class="mono">{a("PDF p. 30", H["spot_link"][1])}</span></h2>
<dl><dt>Product</dt><dd>Sinag Paint Aerosol</dd><dt>Colour / type</dt><dd>Yellow spray</dd>
<dt>Label</dt><dd>“Lead Free”</dd><dt>Manufactured</dt><dd class="mono">May 2022</dd><dt>Bought</dt><dd class="mono">2023</dd>
<dt>Lab</dt><dd>SGS Forensic Laboratories</dd></dl>
<p class="readout"><b>78,000</b><span>ppm lead</span></p>
<div class="meter" role="img" aria-label="Log scale from 10 to 1,000,000 ppm. The 90 ppm limit sits near the left; the sample at 78,000 ppm sits far to the right.">
<span class="track"></span><span class="fill" style="width:{result:.1f}%"></span>
<span class="mark" style="left:{limit:.1f}%"><span>90 ppm limit</span></span>{ticks}</div>
<p class="label">{e(H["spot_kicker"])}</p>
<p><b class="mono" style="font-size:1.3rem">{e(H["spot_count"])}</b> {e(H["spot_count_text"])}</p>
<div class="cells" aria-hidden="true">{cells}</div>
<p class="legend"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p>
<p style="font-size:.88rem">{e(H["spot_note"])}</p>
<p>{a(*H["spot_link"])}</p>
</div>
</section>
{ai_slot("Short seamless 4-second loop, macro shot in a clean white laboratory: a single drop of bright chrome-yellow paint falls into a small clear sample cup and settles, cool grey background, the yellow is the only colour in frame, slow and calm, no logos, no readable text, no people, no hands.", kind="Short looping video (4 s, muted)", ratio="32 / 7")}
<section aria-labelledby="go"><h2 class="section" id="go">Start here</h2>
<div class="grid modules">{modules}</div></section>
<section id="explore" aria-labelledby="ex"><h2 class="section" id="ex">Explore by country</h2>
<p class="intro">{e(C.EXPLORE_INTRO)}</p>
{filter_box("countries")}
{map_figure("panel")}
<div class="table-wrap" role="region" aria-label="Countries" tabindex="0"><table><caption>Household paint standards and latest post-law study, per country</caption>
<thead><tr>{ths}</tr></thead><tbody id="countries">{"".join(rows)}</tbody></table></div>
<p>{a("Open the Philippines report and a brand page", "philippines.html", "button")}</p>
</section>
</div></main>
{lab_footer()}"""
    return page("Lead Paint Ledger · Lab report", "style.css", main)


def lab_detail():
    comp = '<span class="a"></span>' * PH["above"] + "<span></span>" * PH["unresolved"]
    brand_rows = []
    for s in C.BRAND_SAMPLES:
        brand_rows.append(s)
    main = f"""{lab_header()}
<main id="main"><div class="wrap">
<p>{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:2rem;max-width:none">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<div class="grid split">
<article class="panel" id="philippines" aria-labelledby="ph">
<h2 id="ph" style="margin:0;font-size:1.6rem">{e(PH["country"])}</h2>
<dl class="report-head">
<div><dt>Limit</dt><dd class="mono">{e(PH["limit"])}</dd></div>
<div><dt>Law</dt><dd>{a(PH["effective"], PH["law_url"])}</dd></div>
<div><dt>Study</dt><dd>{a(PH["study"], PH["study_url"])}</dd></div>
<div><dt>Purchase</dt><dd>{e(PH["purchase"])}</dd></div>
<div><dt>Phase</dt><dd>{e(PH["phase"])}</dd></div>
<div><dt>Measured above</dt><dd><span class="total" style="font-size:1.3rem">{PH["above"]}/{PH["n"]}</span></dd></div>
</dl>
<p class="label">{e(PH["total_text"])}</p>
<div class="composition" aria-hidden="true">{comp}</div>
<p class="legend"><span>Measured above</span><span class="b">At or below</span><span class="b">Censored below</span><span class="u">Unresolved</span></p>
<div class="grid counts" role="group" aria-label="{e(PH["counts"])}">
<div class="hot"><b>{PH["above"]}</b><span>measured above</span></div><div><b>{PH["below"]}</b><span>measured at or below</span></div>
<div><b>{PH["censored"]}</b><span>censored below</span></div><div><b>{PH["unresolved"]}</b><span>unresolved</span></div></div>
<p class="sub">{e(PH["counts"])}</p>
<p class="sub">{e(PH["binding"])}</p>
<details><summary>Legal &amp; regulatory context</summary><p>{e(PH["context"])}</p></details>
<details open><summary>{e(PH["brands_summary"])}</summary>{sample_table(C.PH_SAMPLES, SAMPLE_CAPTION)}</details>
</article>
{ai_slot("Clinical product photograph on a seamless neutral grey background: one unbranded aerosol paint can with a blank white label, beside a small glass slide with a smear of chrome-yellow paint and a blank specimen tag, flat even studio lighting, monochrome except the yellow, no logos, no readable text, no people.", ratio="3 / 4")}
</div>
<section aria-labelledby="brand">
<p class="label">Brand page</p>
<h2 id="brand" class="section" style="font-size:1.8rem;margin-top:0">{e(B["name"])}</h2>
<p class="sub">{e(B["scope"])}</p>
<p>{e(B["summary"])}</p>
<p class="notice">{e(C.NOTICE)}</p>
{sample_table(brand_rows, BRAND_CAPTION)}
<p class="sub">{e(B["footnote"])}</p>
<p>{a("Open the live brand page", B["live"])}</p>
</section>
</div></main>
{lab_footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Lab report", "style.css", main)


# ---------------------------------------------------------------- paint chip

COUNTRY_COLOURS = {  # background, text
    "Bangladesh": ("#0f6b4f", "#ffffff"), "India": ("#e07a1f", "#1e1b2e"), "Kenya": ("#b3261e", "#ffffff"),
    "Nepal": ("#24418f", "#ffffff"), "Philippines": ("#f7c325", "#1e1b2e"), "Sri Lanka": ("#7a1f3d", "#ffffff"),
}
PAINT = {"Yellow": ("#f7c325", "#1e1b2e"), "Green": ("#1d7a4e", "#ffffff")}
ENTRY_COLOURS = [("#24418f", "#ffffff", "#c9d3ee", "#e8edf8"), ("#f7c325", "#1e1b2e", "#fbe29a", "#fdf3d2"),
                 ("#1d7a4e", "#ffffff", "#bfe0cf", "#e4f2ea")]

CHIP_CSS = """
:root{--paper:#f6f7fa;--ink:#1e1b2e;--muted:#4c4860;--line:#d9dae2;--yellow:#f7c325;--white:#fff;
--round:ui-rounded,"SF Pro Rounded","Nunito","Varela Round","Arial Rounded MT Bold","Segoe UI",system-ui,sans-serif}
*{box-sizing:border-box}
html{background:var(--paper);color:var(--ink);font:500 1rem/1.55 var(--round)}
body{margin:0}
a{color:var(--ink);text-decoration-thickness:2px;text-underline-offset:.2em}
:focus-visible{outline:3px solid var(--ink);outline-offset:3px;box-shadow:0 0 0 7px var(--yellow);border-radius:6px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:#fff;padding:.5rem 1rem;z-index:9}
.skip:focus{left:1rem}
.wrap{max-width:1200px;margin:0 auto;padding:0 1.25rem}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;padding-top:1rem;padding-bottom:1rem}
.wordmark{display:flex;align-items:center;gap:.6rem;font-weight:800;font-size:1.2rem;text-decoration:none}
.wordmark i{display:grid;grid-template-rows:1fr 1fr 1fr;width:1.4rem;height:2.2rem;border-radius:4px;overflow:hidden;box-shadow:0 0 0 2px var(--ink)}
.wordmark i b:nth-child(1){background:#f7c325}.wordmark i b:nth-child(2){background:#fbe29a}.wordmark i b:nth-child(3){background:#fdf3d2}
header nav{display:flex;flex-wrap:wrap;gap:.3rem}
header nav a{text-decoration:none;font-weight:700;font-size:.88rem;padding:.35rem .75rem;border-radius:999px}
header nav a:hover{background:var(--ink);color:#fff}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,26rem);gap:2.5rem;align-items:center;padding:1.5rem 0 3rem}
.kicker{font-weight:700;color:var(--muted);margin:0 0 .6rem}
h1{font-size:clamp(2.5rem,6vw,4.8rem);line-height:.98;font-weight:900;letter-spacing:-.035em;margin:0 0 1.2rem;max-width:12ch}
.deck{font-size:1.3rem;line-height:1.4;font-weight:600;max-width:32ch;margin:0 0 1.5rem}
.hooks{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin:0 0 1.6rem;padding:0;list-style:none}
.hooks li{background:#fff;border-radius:14px;padding:1rem;box-shadow:inset 0 0 0 2px var(--line)}
.hooks b{display:block;font-size:1.05rem;font-weight:900}
.hooks p{margin:.3rem 0 0;font-size:.92rem}
.button{display:inline-block;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;padding:.85rem 1.4rem;border-radius:999px}
.button:hover{background:#000}
.chip{border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 18px 40px -20px #1e1b2e66,0 0 0 1px var(--line)}
.chip .swatch{padding:1.4rem 1.4rem 1.2rem;min-height:15rem;display:flex;flex-direction:column;justify-content:flex-end}
.chip .big{font-size:clamp(3.4rem,8vw,5.6rem);font-weight:900;line-height:.9;letter-spacing:-.04em}
.chip .big small{display:block;font-size:1.1rem;line-height:1.3;letter-spacing:0;font-weight:800;margin-top:.5rem}
.chip .meta{padding:1rem 1.4rem 1.3rem}
.chip .meta h2{font-size:1.2rem;margin:0}
.chip .meta p{margin:.4rem 0 0;font-size:.92rem}
.claim{display:inline-block;margin-top:.8rem;font-weight:800;background:#fff;color:var(--ink);border-radius:999px;padding:.3rem .8rem}
.dots{display:flex;flex-wrap:wrap;gap:5px;margin:.8rem 0}
.dots span{width:15px;height:15px;border-radius:50%;border:2px dashed var(--muted)}
.dots .a{background:var(--yellow);border:2px solid var(--ink)}
.legend{display:flex;gap:1rem;flex-wrap:wrap;font-size:.82rem;font-weight:700;color:var(--muted)}
.legend span::before{content:"";display:inline-block;width:.8rem;height:.8rem;border-radius:50%;margin-right:.35rem;vertical-align:-.1rem;background:var(--yellow);border:2px solid var(--ink)}
.legend .u::before{background:none;border:2px dashed var(--muted)}
.ai-slot{margin:0;border-radius:18px;background:conic-gradient(from 90deg at 50% 50%,#fdf3d2,#e8edf8,#e4f2ea,#fbe0dc,#fdf3d2);display:flex;align-items:flex-end;padding:1.1rem;box-shadow:inset 0 0 0 3px #fff,0 0 0 2px var(--line)}
.ai-slot figcaption{background:#fff;border-radius:12px;padding:.9rem 1rem;max-width:44rem;font-size:.92rem}
.ai-label{display:block;font-weight:900}
.ai-kind{display:block;font-size:.8rem;font-weight:700;color:var(--muted);margin:.1rem 0 .3rem}
.ai-prompt{display:block}
section{padding:2rem 0}
h2.section{font-size:clamp(1.8rem,3.5vw,2.6rem);font-weight:900;letter-spacing:-.025em;margin:0 0 .4rem;line-height:1.05}
.intro{max-width:60ch;margin:0 0 1.4rem;font-size:1.05rem}
.fan{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4rem}
.strip{border-radius:16px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 0 0 1px var(--line)}
.strip > div{padding:1rem 1.2rem}
.strip .t1{min-height:9rem;display:flex;flex-direction:column;justify-content:flex-end}
.strip .fig{font-size:3.4rem;font-weight:900;line-height:.9;letter-spacing:-.04em}
.strip .figl{font-weight:700;font-size:.9rem;margin-top:.3rem}
.strip h3{margin:0;font-size:1.2rem;font-weight:900}
.strip p{margin:.3rem 0 0;font-size:.92rem}
.strip .t3{flex:1;display:flex;align-items:flex-end}
.strip a{font-weight:800}
.filter{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;margin:0 0 1.2rem}
.filter label{font-weight:800}
.filter input{font:600 1rem var(--round);padding:.65rem 1rem;border:2px solid var(--ink);border-radius:999px;min-width:17rem;background:#fff;color:var(--ink)}
.filter output{font-weight:700;color:var(--muted);font-size:.9rem}
.swatches{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(15.5rem,1fr));gap:1.2rem}
.sw{border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 0 0 1px var(--line);display:flex;flex-direction:column}
.sw .top{padding:1rem 1.1rem 1.1rem;min-height:9.5rem;display:flex;flex-direction:column;justify-content:space-between}
.sw h3{margin:0;font-size:1.25rem;font-weight:900}
.sw .pct{font-size:3.6rem;font-weight:900;line-height:.9;letter-spacing:-.04em}
.sw .pct small{display:block;font-size:.88rem;line-height:1.3;letter-spacing:0;font-weight:700;margin-top:.45rem}
.sw .none{font-size:1.5rem;font-weight:900;line-height:1.1}
.sw .row{padding:.55rem 1.1rem;font-size:.9rem;font-weight:600}
.sw .row b{font-weight:900}
.sw a{display:block;padding:.7rem 1.1rem .9rem;font-weight:800}
.notice{background:#fff;border-radius:14px;padding:.8rem 1rem;box-shadow:inset 0 0 0 2px var(--ink);max-width:62ch;font-weight:600}
footer .wrap{display:flex;gap:1.5rem;flex-wrap:wrap;padding-top:1.5rem;padding-bottom:2.5rem;font-weight:700}
.sub{display:block;color:var(--muted);font-size:.86rem;font-weight:600}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,20rem);gap:2rem;align-items:start}
.tall{border-radius:20px;overflow:hidden;background:#fff;box-shadow:0 0 0 1px var(--line)}
.tall .head{padding:1.3rem 1.4rem;display:flex;flex-wrap:wrap;gap:1rem 2rem;justify-content:space-between;align-items:flex-end}
.tall .head h2{margin:0;font-size:2.2rem;font-weight:900;letter-spacing:-.03em}
.tall .head a{font-weight:800}
.tall .body{padding:1.3rem 1.4rem}
.score{display:flex;align-items:flex-end;gap:1.5rem;flex-wrap:wrap}
.score .big{font-size:clamp(4rem,10vw,7rem);font-weight:900;line-height:.85;letter-spacing:-.05em}
.score p{margin:0}
.layers{display:flex;height:2.6rem;border-radius:999px;overflow:hidden;margin:1rem 0 .5rem;box-shadow:inset 0 0 0 2px var(--ink)}
.layers .a{background:var(--yellow);border-right:2px solid var(--ink)}
.layers .u{background:repeating-linear-gradient(-45deg,#fff 0 6px,#e4e2ea 6px 12px)}
.pills{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}
.pills span{border-radius:999px;padding:.35rem .8rem;font-weight:800;font-size:.88rem;box-shadow:inset 0 0 0 2px var(--ink)}
.pills .hot{background:var(--yellow)}
details{margin:1rem 0}
summary{cursor:pointer;font-weight:800}
details p{max-width:72ch}
.cards{list-style:none;padding:0;margin:1.2rem 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(16rem,1fr));gap:1.2rem}
.pc{border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 0 0 1px var(--line)}
.pc .top{padding:1rem 1.1rem 1.2rem;min-height:9rem;display:flex;flex-direction:column;justify-content:space-between}
.pc .top .ppm{font-size:2.9rem;font-weight:900;line-height:.9;letter-spacing:-.035em}
.pc .top .ppm small{display:block;font-size:.85rem;line-height:1.3;font-weight:700;letter-spacing:0;margin-top:.4rem}
.pc .top p{margin:0;font-weight:800}
.pc .unit{font-size:1.2rem;letter-spacing:0}
.pc dl{margin:0;padding:.8rem 1.1rem 1rem;display:grid;grid-template-columns:auto 1fr;gap:.25rem .8rem;font-size:.88rem}
.pc dt{color:var(--muted);font-weight:700}.pc dd{margin:0;font-weight:600}
@media (max-width:900px){.hero,.split{grid-template-columns:1fr}.fan{grid-template-columns:1fr}}
@media (max-width:640px){.hooks{grid-template-columns:1fr}.filter input{min-width:0;width:100%}}
"""


def chip_header():
    return f"""<header class="top"><div class="wrap">
<a class="wordmark" href="index.html"><i aria-hidden="true"><b></b><b></b><b></b></i>Lead Paint Ledger</a>
<nav aria-label="Main">{nav()}</nav></div></header>"""


def chip_footer():
    return f"""<footer><div class="wrap">{a("Download samples · CSV", C.DOCS + "samples.csv")}{a("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>"""


def paint_card(s):
    bg, fg = PAINT[s["colour"]]
    claim = f'<dt>Label claim</dt><dd>“{a(*s["claim"])}”</dd>' if s["claim"] else ""
    name = a(s["brand"], s["brand_href"]) if s["brand_href"] else e(s["brand"])
    return f"""<li class="pc"><div class="top" style="background:{bg};color:{fg}">
<p>One sample · {e(s["colour"])} · {e(s["type"])}</p>
<span class="ppm">{e(s["ppm"].rsplit(" ", 1)[0])}<span class="unit"> ppm</span><small>{e(s["status"])}</small></span></div>
<dl><dt>Brand</dt><dd>{name}</dd>{claim}<dt>Purchase</dt><dd>{e(s["place"])} · {e(s["when"])}</dd>
<dt>Study team</dt><dd>{e(s["ngo"])}</dd><dt>Lab</dt><dd>{e(s["lab"])}</dd><dt>Source</dt><dd>{a(s["page"], s["url"])}</dd></dl></li>"""


def chip_home():
    dots = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    fan = "".join(f"""<article class="strip">
<div class="t1" style="background:{c[0]};color:{c[1]}"><span class="fig">{e(x["figure"])}</span><span class="figl">{e(x["figure_label"])}</span></div>
<div class="t2" style="background:{c[2]}"><h3>{e(x["title"])}</h3></div>
<div class="t3" style="background:{c[3]}"><div><p>{e(x["text"])}</p><p>{a(x["action"], x["href"])}</p></div></div>
</article>""" for x, c in zip(C.ENTRIES, ENTRY_COLOURS))
    sws = []
    for c in C.COUNTRIES:
        bg, fg = COUNTRY_COLOURS[c[0]]
        latest = c[5]
        figure = (f'<span class="pct">{C.pct(latest[1], latest[2])}%<small>{latest[1]}/{latest[2]} above applicable limits in the {latest[0]} study</small></span>'
                  if latest else '<span class="none">No post-law study</span>')
        sws.append(f"""<li class="sw" data-name="{e(c[0])}"><div class="top" style="background:{bg};color:{fg}"><h3>{e(c[0])}</h3>{figure}</div>
<p class="row" style="background:{bg}22">Household standard <b>{c[1]} ppm</b>, effective <b>{e(c[2])}</b></p>
<p class="row" style="background:{bg}11">{c[3]} report{"s" if c[3] != 1 else ""} · {c[4]} physical samples</p>
{a("Open " + c[0] + " ledger", C.DOCS + "index.html#" + C.country_slug(c[0]))}</li>""")
    main = f"""{chip_header()}
<main id="main"><div class="wrap">
<section class="hero" aria-labelledby="h1">
<div>
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
<ul class="hooks"><li><b>By year-end 2020</b><p>{e(H["unep"])} {a(*H["unep_link"])}</p></li>
<li><b>As of 16 January 2024</b><p>{e(H["who"])} {a(*H["who_link"])}</p></li></ul>
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<div>
<article class="chip" aria-labelledby="chipname">
<div class="swatch" style="background:#f7c325;color:#1e1b2e"><span class="big">78,000<small>ppm lead · one yellow spray sample</small></span>
<span class="claim">Label said “Lead Free”</span></div>
<div class="meta"><h2 id="chipname">Sinag Paint Aerosol · Yellow</h2>
<p>{e(H["spot_note"])}</p><p>{a(*H["spot_link"])}</p></div></article>
<p class="kicker" style="margin-top:1.4rem">{e(H["spot_kicker"])}</p>
<p><b style="font-size:1.6rem;font-weight:900">{e(H["spot_count"])}</b> {e(H["spot_count_text"])}</p>
<div class="dots" aria-hidden="true">{dots}</div>
<p class="legend"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p>
</div>
</section>
{ai_slot("Flat, friendly vector illustration: a fan of blank paint swatch cards in sunny yellow, leaf green, brick red and ink blue spread across a pale background, one yellow card lifted slightly with a small magnifying glass resting on it, soft long shadows, rounded shapes, no logos, no text or numbers on the cards, no people.", ratio="24 / 7")}
<section aria-labelledby="go"><h2 class="section" id="go">Pick a starting point</h2>
<div class="fan">{"".join(fan)}</div></section>
<section id="explore" aria-labelledby="ex">
<div class="split">
<div><h2 class="section" id="ex">Explore by country</h2><p class="intro">{e(C.EXPLORE_INTRO)}</p>{filter_box("countries")}</div>
{ai_slot("Short seamless looping animation, flat illustration: a dented yellow paint can on a market shelf rocks gently while one drip of yellow paint slides down its side and reappears at the top, bright cheerful palette, rounded shapes, no logos, no text, no people.", kind="Short looping video (3 s, muted)", ratio="4 / 3")}
</div>
{map_figure("chip-map")}
<ul class="swatches" id="countries">{"".join(sws)}</ul>
<p style="margin-top:1.5rem">{a("Open the Philippines strip and a brand page", "philippines.html", "button")}</p>
</section>
</div></main>
{chip_footer()}"""
    return page("Lead Paint Ledger · Paint chip", "style.css", main)


def chip_detail():
    bg, fg = COUNTRY_COLOURS["Philippines"]
    pa = 100 * PH["above"] / PH["n"]
    main = f"""{chip_header()}
<main id="main"><div class="wrap">
<p>{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:clamp(2.2rem,5vw,3.4rem);max-width:none">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article class="tall" id="philippines" aria-labelledby="ph">
<div class="head" style="background:{bg};color:{fg}"><h2 id="ph">{e(PH["country"])}</h2>
<p style="margin:0;font-weight:800">{e(PH["limit"])} · {a(PH["effective"], PH["law_url"])}</p></div>
<div class="body">
<p style="font-weight:800;margin-top:0">{a(PH["study"], PH["study_url"])} · bought {e(PH["purchase"])} · {e(PH["phase"])}</p>
<div class="score"><span class="big">{PH["above"]}/{PH["n"]}</span><p><b>{e(PH["total_text"])}</b></p></div>
<div class="layers" aria-hidden="true"><span class="a" style="width:{pa:.2f}%"></span><span class="u" style="width:{100 - pa:.2f}%"></span></div>
<p class="legend"><span>Measured above</span><span class="u">Unresolved</span></p>
<div class="pills"><span class="hot">{PH["above"]} measured above</span><span>{PH["below"]} measured at or below</span><span>{PH["censored"]} censored below</span><span>{PH["unresolved"]} unresolved</span></div>
<p class="sub">{e(PH["counts"])}</p>
<p class="sub">{e(PH["binding"])}</p>
<details><summary>Legal &amp; regulatory context</summary><p>{e(PH["context"])}</p></details>
<details open><summary>{e(PH["brands_summary"])}</summary><ul class="cards" aria-label="{e(SAMPLE_CAPTION)}">{"".join(paint_card(s) for s in C.PH_SAMPLES)}</ul></details>
</div></article>
<section aria-labelledby="brand">
<p class="kicker">Brand page</p>
<h2 class="section" id="brand">{e(B["name"])}</h2>
<p class="sub">{e(B["scope"])}</p>
<p class="intro">{e(B["summary"])}</p>
<p class="notice">{e(C.NOTICE)}</p>
<ul class="cards" aria-label="{e(BRAND_CAPTION)}">{"".join(paint_card(s) for s in C.BRAND_SAMPLES)}</ul>
<p class="sub">{e(B["footnote"])}</p>
<p>{a("Open the live brand page", B["live"])}</p>
</section>
</div></main>
{chip_footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Paint chip", "style.css", main)


DOSSIER_CSS += map_css(land="#ece3cc", coast="#c9bc9a", low="#c9d6e8", mid="#6f8fb8", high="#284b7a", none="#fcfaf4",
                       ink="#1d2430", halo="#fcfaf4", font="var(--type)", value_font="var(--type)")
LAB_CSS += map_css(land="#e4e7eb", coast="#ffffff", low="#fde9a6", mid="#f5b700", high="#a36f00", none="#ffffff",
                   ink="#15171a", halo="#ffffff", font="var(--sans)", value_font="var(--mono)")
CHIP_CSS += map_css(land="#e6e7ee", coast="#ffffff", low="#fbe29a", mid="#f7c325", high="#e07a1f", none="#ffffff",
                    ink="#1e1b2e", halo="#ffffff", font="var(--round)")
CHIP_CSS += ".chip-map{background:#fff;border-radius:18px;padding:1rem 1.2rem;box-shadow:0 0 0 1px var(--line)}\n"

DIRECTIONS = {
    "dossier": (DOSSIER_CSS, dossier_home, dossier_detail),
    "lab-report": (LAB_CSS, lab_home, lab_detail),
    "paint-chip": (CHIP_CSS, chip_home, chip_detail),
}


GALLERY = [
    ("dossier", "Evidence dossier", "An investigative case file with serif headlines, manila and paper tones, a highlighted PDF page, and red rubber-stamped dates."),
    ("lab-report", "Lab report", "A scientific instrument readout: monochrome panels, dense tables, monospace numbers, and lead-chromate yellow used only for results above the limit."),
    ("paint-chip", "Paint chip", "Friendly and visual: swatch-card layouts, each sample coloured by its paint colour, each country by its own swatch, and very large numbers."),
    ("atlas", "Nautical atlas", "A sea chart where the map leads: a cartouche holds the headline, an inset map pins the Philippines finding, and the explorer is the chart itself."),
    ("bulletin", "Public bulletin", "Safety-signage poster: condensed capitals, safety orange, and warning plates setting 78,000 ppm against the 90 ppm limit in force."),
    ("riso", "Riso zine", "Two-ink activist print: blue and fluoro pink overprint, halftone dots, cut-out slips and a slightly misregistered map."),
    ("exhibition", "Exhibition", "Museum wall labels and white space: the sample shown as an object in a vitrine, the map drawn quietly like a floor plan."),
    ("account-ledger", "Account ledger", "Green-ruled bookkeeping paper: every fact is a dated entry, results above the limit are in red ink, and the map is ruled into the page."),
]
MAP_LED = {"atlas", "bulletin", "riso", "exhibition", "account-ledger"}

GALLERY_STYLE = """
:root{--bg:#f1f1ef;--ink:#1a1a1a;--muted:#555;--line:#cfcfcb;--desk-scale:.5;--phone-scale:.7}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);font:1rem/1.5 system-ui,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
body{margin:0}
a{color:var(--ink);text-underline-offset:.2em}
:focus-visible{outline:3px solid #1a56db;outline-offset:3px}
.wrap{max-width:1240px;margin:0 auto;padding:1.5rem 1.25rem 3rem}
header h1{font-size:clamp(1.6rem,3vw,2.2rem);margin:0 0 .3rem;letter-spacing:-.02em}
header p{margin:0 0 .4rem;max-width:72ch;color:var(--muted)}
.direction{border-top:2px solid var(--ink);padding:1.5rem 0 2rem;margin-top:1.5rem}
.direction-head{display:flex;flex-wrap:wrap;gap:.5rem 2rem;align-items:baseline;justify-content:space-between}
.direction h2{margin:0;font-size:1.4rem}
.direction .desc{margin:.25rem 0 1rem;max-width:80ch}
fieldset{border:0;padding:0;margin:0 0 1rem;display:flex;flex-wrap:wrap;gap:.4rem 1rem;align-items:center}
legend{float:left;font-weight:600;margin-right:.6rem}
fieldset label{display:inline-flex;align-items:center;gap:.35rem;padding:.3rem .7rem;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}
fieldset input{accent-color:var(--ink)}
.frames{display:flex;gap:1.5rem;align-items:flex-start;flex-wrap:wrap}
.frame{margin:0}
.frame figcaption{font-size:.85rem;color:var(--muted);margin-bottom:.4rem;display:flex;gap:1rem;justify-content:space-between}
.viewport{overflow:hidden;background:#fff;border:1px solid var(--line);box-shadow:0 8px 24px -16px #0006}
.desk .viewport{width:calc(1280px * var(--desk-scale));height:calc(860px * var(--desk-scale))}
.desk iframe{width:1280px;height:860px}
.phone .viewport{width:calc(375px * var(--phone-scale));height:calc(760px * var(--phone-scale));border-radius:calc(28px * var(--phone-scale));border:6px solid #222}
.phone iframe{width:375px;height:760px}
iframe{border:0;display:block;transform-origin:0 0}
.desk iframe{transform:scale(var(--desk-scale))}
.phone iframe{transform:scale(var(--phone-scale))}
.notes{font-size:.9rem;color:var(--muted);max-width:80ch}
.jump{display:flex;flex-wrap:wrap;gap:.4rem .9rem;margin:1rem 0 0;padding:0;list-style:none;font-size:.92rem}
.tag{font-size:.75rem;font-weight:600;border:1px solid var(--ink);border-radius:999px;padding:.05rem .5rem;margin-left:.5rem;vertical-align:.15rem}
@media (min-width:1220px){:root{--desk-scale:.62;--phone-scale:.7}}
@media (max-width:980px){:root{--desk-scale:.42;--phone-scale:.62}}
@media (max-width:620px){:root{--desk-scale:.26;--phone-scale:.8}}
"""


def gallery():
    jump = "".join(f'<li><a href="#{d}">{e(t)}</a></li>' for d, t, _ in GALLERY)
    rows = []
    for i, (d, title, desc) in enumerate(GALLERY, 1):
        tag = '<span class="tag">New</span>' if d in MAP_LED else ""
        rows.append(f"""<section class="direction" id="{d}" aria-labelledby="h-{d}" data-dir="{d}">
<div class="direction-head"><h2 id="h-{d}">{i}. {e(title)}{tag}</h2><a href="{d}/index.html">Open full page</a></div>
<p class="desc">{e(desc)}</p>
<fieldset><legend>Screen</legend>
<label><input type="radio" name="s-{d}" value="index.html" checked> Home</label>
<label><input type="radio" name="s-{d}" value="philippines.html"> Philippines card and brand page</label></fieldset>
<div class="frames">
<figure class="frame desk"><figcaption><span>Desktop, 1280 px</span></figcaption><div class="viewport"><iframe title="{e(title)}, desktop" src="{d}/index.html" loading="lazy"></iframe></div></figure>
<figure class="frame phone"><figcaption><span>Phone, 375 px</span></figcaption><div class="viewport"><iframe title="{e(title)}, phone" src="{d}/index.html" loading="lazy"></iframe></div></figure>
</div>
</section>""")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lead Paint Ledger · Design studies</title>
<link rel="icon" href="data:,">
<style>{GALLERY_STYLE}</style>
</head>
<body>
<div class="wrap">
<header>
<h1>Lead Paint Ledger: {len(GALLERY)} design directions</h1>
<p>Each direction uses the same real text and numbers from <a href="../docs/index.html">the live site in docs/</a>. Every direction shows the home page (hero, three entry cards, and the country explorer with its map) and one detailed screen (the Philippines law vs reality card and the Sinag Paint Aerosol brand page). The left frame is a 1280 px desktop and the right frame is a 375 px phone, both scaled to fit.</p>
<p>The map comes from the live site’s Natural Earth outline. Each country links to its timeline, and the filter dims the others. Hatched boxes marked “AI illustration — no real brands” show where a generated image or short loop would go. Each one contains its exact generation prompt.</p>
<nav aria-label="Directions"><ul class="jump">{jump}</ul></nav>
</header>
{"".join(rows)}
<p class="notes">These are static studies. They do not change docs/ or the site builder. Links in the studies point to the real pages in docs/. To regenerate them after editing <code>design-studies/content.py</code>, <code>build_studies.py</code> or <code>more_directions.py</code>, run <code>python design-studies/build_studies.py</code>.</p>
</div>
<script>
document.querySelectorAll(".direction").forEach(section => {{
  const dir = section.dataset.dir;
  section.querySelectorAll('input[type="radio"]').forEach(radio => {{
    radio.addEventListener("change", () => {{
      section.querySelectorAll("iframe").forEach(frame => {{ frame.src = dir + "/" + radio.value; }});
    }});
  }});
}});
</script>
</body>
</html>
"""


def main():
    import more_directions  # registers the five map-led directions
    DIRECTIONS.update(more_directions.DIRECTIONS)
    for folder, (css, home, detail) in DIRECTIONS.items():
        out = ROOT / folder
        out.mkdir(exist_ok=True)
        (out / "style.css").write_text(css.lstrip(), encoding="utf-8", newline="\n")
        (out / "index.html").write_text(home(), encoding="utf-8", newline="\n")
        (out / "philippines.html").write_text(detail(), encoding="utf-8", newline="\n")
    (ROOT / "index.html").write_text(gallery(), encoding="utf-8", newline="\n")
    print("Built", ", ".join(DIRECTIONS), "and the gallery")


if __name__ == "__main__":
    main()
