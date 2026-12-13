"""Five more map-led design directions: atlas, bulletin, riso, exhibition, ledger.

Uses the same shared content (content.py), helpers (build_studies.py) and
map component (map_svg.py) as the first three studies.
"""

import build_studies as S
import content as C
import map_svg as M

e, a, page, ai_slot, filter_box, latest_text = S.e, S.a, S.page, S.ai_slot, S.filter_box, S.latest_text
sample_table, map_figure, map_css = S.sample_table, S.map_figure, S.map_css
H, PH, B = C.HERO, C.PH, C.BRAND
GITHUB = "https://github.com/Rahmat9009/lead-paint-ledger"
PH_VIEW = "684 146 140 110"  # crop of the map around the Philippines


def nav():
    return S.nav()


def footer():
    return f'<footer class="foot"><div class="wrap">{a("Download samples · CSV", C.DOCS + "samples.csv")}{a("Source code and data", GITHUB)}</div></footer>'


def header(mark=""):
    return f"""<header class="top"><div class="wrap">
<a class="wordmark" href="index.html">{mark}Lead Paint Ledger</a>
<nav aria-label="Main">{nav()}</nav></div></header>"""


def hooks_list(cls="hooks", date1="Year-end 2020", date2="16 Jan 2024"):
    return f"""<ol class="{cls}">
<li><span class="when">{date1}</span><p>{e(H["unep"])} {a(*H["unep_link"])}</p></li>
<li><span class="when">{date2}</span><p>{e(H["who"])} {a(*H["who_link"])}</p></li></ol>"""


def entries(cls="entry"):
    return "".join(f"""<article class="{cls}"><h3>{e(x["title"])}</h3>
<p class="fig"><b>{e(x["figure"])}</b> <span>{e(x["figure_label"])}</span></p>
<p>{e(x["text"])}</p><p class="go">{a(x["action"], x["href"])}</p></article>""" for x in C.ENTRIES)


def country_items(cls="place"):
    out = []
    for c in C.COUNTRIES:
        out.append(f"""<li class="{cls}" data-name="{e(c[0])}"><h3>{a(c[0], C.DOCS + "index.html#" + C.country_slug(c[0]))}</h3>
<p>Household standard <b>{c[1]} ppm</b>, effective {e(c[2])}</p>
<p>{c[3]} report{"s" if c[3] != 1 else ""} · {c[4]} physical samples</p>
<p class="latest">Latest post-law study: <b>{e(latest_text(c))}</b></p></li>""")
    return "".join(out)


def explorer(map_cls="", list_cls="places", item_cls="place", heading="Explore by country"):
    return f"""<section id="explore" aria-labelledby="ex">
<h2 id="ex">{e(heading)}</h2>
<p class="intro">{e(C.EXPLORE_INTRO)}</p>
{filter_box("countries")}
{map_figure(map_cls)}
<ul class="{list_cls}" id="countries">{country_items(item_cls)}</ul>
</section>"""


def ph_study_block(cls="study"):
    return f"""<div class="{cls}">
<p class="meta">{a(PH["study"], PH["study_url"])} · bought {e(PH["purchase"])} · {e(PH["phase"])}</p>
<p class="total"><b>{PH["above"]}/{PH["n"]}</b> <span>{e(PH["total_text"])}</span></p>
<ul class="counts" aria-label="{e(PH["counts"])}">
<li class="hot"><b>{PH["above"]}</b> measured above</li><li><b>{PH["below"]}</b> measured at or below</li>
<li><b>{PH["censored"]}</b> censored below</li><li><b>{PH["unresolved"]}</b> unresolved</li></ul>
<p class="sub">{e(PH["counts"])}</p>
<p class="sub">{e(PH["binding"])}</p>
</div>"""


def ph_context():
    return f'<details><summary>Legal &amp; regulatory context</summary><p>{e(PH["context"])}</p></details>'


def ph_brands():
    return f'<details open><summary>{e(PH["brands_summary"])}</summary>{sample_table(C.PH_SAMPLES, S.SAMPLE_CAPTION)}</details>'


def brand_block(extra=""):
    return f"""<section class="brand" aria-labelledby="brand">
<p class="eyebrow">Brand page</p>
<h2 id="brand">{e(B["name"])}</h2>
<p class="sub">{e(B["scope"])}</p>
<p>{e(B["summary"])}</p>
<p class="notice">{e(C.NOTICE)}</p>
{extra}
{sample_table(C.BRAND_SAMPLES, S.BRAND_CAPTION)}
<p class="sub">{e(B["footnote"])}</p>
<p>{a("Open the live brand page", B["live"])}</p>
</section>"""


BASE = """
*{box-sizing:border-box}
body{margin:0}
.skip{position:absolute;left:-999px;top:0;background:#000;color:#fff;padding:.5rem 1rem;z-index:9}
.skip:focus{left:1rem}
.wrap{max-width:1200px;margin:0 auto;padding:0 1.25rem}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:.6rem 1.5rem;flex-wrap:wrap;padding-top:.9rem;padding-bottom:.9rem}
header.top nav{display:flex;flex-wrap:wrap;gap:.2rem .9rem}
.wordmark{text-decoration:none}
.sub{display:block;font-size:.86em}
.foot .wrap{display:flex;gap:1.5rem;flex-wrap:wrap;padding-top:1.5rem;padding-bottom:2.5rem}
.filter{display:flex;flex-wrap:wrap;gap:.5rem 1rem;align-items:center;margin:0 0 1rem}
.filter input{font:inherit;padding:.55rem .8rem;min-width:16rem}
.table-wrap{overflow-x:auto;margin:1rem 0}
table{border-collapse:collapse;width:100%}
caption{text-align:left;padding:.4rem 0;font-weight:700}
th,td{text-align:left;vertical-align:top;padding:.55rem .6rem}
.counts{list-style:none;padding:0;margin:1rem 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.counts b{display:block}
details{margin:1rem 0}
summary{cursor:pointer;font-weight:700}
details p{max-width:72ch}
.places{list-style:none;padding:0;margin:1rem 0 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(16rem,1fr))}
.place h3{margin:0 0 .3rem}
.place p{margin:.15rem 0}
@media (max-width:640px){
 .filter input{min-width:0;width:100%}
 .counts{grid-template-columns:repeat(2,1fr)}
 .table-wrap table,.table-wrap thead,.table-wrap tbody,.table-wrap tr,.table-wrap td,.table-wrap caption{display:block}
 .table-wrap thead{position:absolute;left:-9999px}
 .table-wrap td{display:grid;grid-template-columns:8rem 1fr;gap:.5rem;padding:.25rem 0}
 .table-wrap td::before{content:attr(data-label);opacity:.8;font-size:.85em}
 .table-wrap tr{padding:.5rem 0}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""


# ================================================================ 4. nautical atlas

ATLAS_CSS = BASE + """
:root{--sea:#dde9ef;--sea2:#c8dbe5;--land:#f4eedc;--ink:#14284a;--muted:#3e5270;--coral:#b23a1a;--paper:#fbf9f3;
--sans:"Avenir Next",Avenir,"Gill Sans","Gill Sans MT","Segoe UI",system-ui,sans-serif}
html{background:var(--paper);color:var(--ink);font:400 1rem/1.6 var(--sans)}
a{color:var(--ink);text-decoration-thickness:1px;text-underline-offset:.22em}
a:hover{color:var(--coral)}
:focus-visible{outline:3px solid var(--coral);outline-offset:3px}
header.top{background:var(--paper);border-bottom:1px solid var(--sea2)}
.wordmark{font-weight:700;font-size:1.15rem;color:var(--ink);display:flex;align-items:center;gap:.6rem;letter-spacing:.01em}
.rose{width:1.8rem;height:1.8rem;border-radius:50%;border:1.5px solid var(--ink);position:relative;display:inline-block}
.rose::before{content:"";position:absolute;left:50%;top:2px;bottom:2px;width:0;border-left:1.5px solid var(--ink)}
.rose::after{content:"";position:absolute;top:50%;left:2px;right:2px;height:0;border-top:1.5px solid var(--ink)}
header.top nav a{font-size:.88rem;text-decoration:none;font-weight:600}
.chart{background:var(--sea) repeating-radial-gradient(circle at 78% 60%,transparent 0 38px,#ffffff66 38px 39px);border-bottom:1px solid var(--sea2)}
.hero{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:2rem;padding:2.2rem 0;align-items:start}
.cartouche{background:var(--paper);border:1px solid var(--ink);outline:4px double var(--ink);outline-offset:4px;padding:1.6rem 1.8rem;margin:8px}
.kicker{font-size:.85rem;font-weight:600;color:var(--muted);margin:0 0 .6rem;letter-spacing:.02em}
h1{font-weight:300;font-size:clamp(2.2rem,4.6vw,3.8rem);line-height:1.04;letter-spacing:-.02em;margin:0 0 1rem}
.deck{font-size:1.2rem;line-height:1.45;margin:0 0 1.2rem;max-width:38ch}
.hooks{list-style:none;padding:0;margin:0 0 1.4rem}
.hooks li{display:grid;grid-template-columns:7.5rem 1fr;gap:1rem;border-top:1px solid var(--sea2);padding:.7rem 0}
.hooks .when{font-weight:700;font-size:.9rem;font-variant-numeric:tabular-nums}
.hooks p{margin:0}
.button{display:inline-block;border:1.5px solid var(--ink);padding:.6rem 1.1rem;font-weight:700;text-decoration:none;background:var(--paper)}
.button:hover{background:var(--ink);color:var(--paper)}
.note{background:var(--paper);border:1px solid var(--ink);padding:1.2rem 1.3rem}
.note h2{font-size:.95rem;margin:0 0 .3rem;font-weight:700;color:var(--muted)}
.note .ppm{font-size:3.4rem;font-weight:300;line-height:1;display:block;color:var(--coral)}
.note .ppm small{font-size:1rem;font-weight:600;color:var(--ink)}
.inset{border:1px solid var(--ink);background:var(--sea);margin:1rem 0}
.inset .land path{fill:var(--land);stroke:#b9b29a;stroke-width:.4}
.map.inset .country path{fill:var(--coral);stroke:var(--ink);stroke-width:.6}
.inset circle{fill:#fff;stroke:var(--ink);stroke-width:1.2;r:3}
.inset-cap{font-size:.78rem;color:var(--muted);margin:-.6rem 0 .8rem}
.count{font-size:1.4rem;font-weight:700}
.dots{display:flex;flex-wrap:wrap;gap:4px;margin:.5rem 0}
.dots span{width:12px;height:12px;border-radius:50%;border:1.5px dashed var(--muted)}
.dots .a{background:var(--coral);border:1.5px solid var(--ink)}
.key{display:flex;gap:1rem;font-size:.8rem;color:var(--muted);flex-wrap:wrap}
.key span::before{content:"";display:inline-block;width:.7rem;height:.7rem;border-radius:50%;background:var(--coral);border:1.5px solid var(--ink);margin-right:.3rem;vertical-align:-.05rem}
.key .u::before{background:none;border:1.5px dashed var(--muted)}
#explore{padding:2rem 0 2.5rem}
#explore h2,section h2{font-weight:300;font-size:clamp(1.8rem,3.4vw,2.6rem);margin:0 0 .4rem;letter-spacing:-.015em}
.intro{max-width:62ch;margin:0 0 1rem}
.filter label{font-weight:700}
.filter input{border:1.5px solid var(--ink);background:var(--paper);color:var(--ink)}
.filter output{font-size:.85rem;color:var(--muted)}
.atlas{background:var(--sea);border:1px solid var(--ink);padding:.8rem}
.places{gap:0;border-top:1px solid var(--ink)}
.place{padding:.8rem 1rem .9rem 0;border-bottom:1px solid var(--sea2)}
.place h3{font-weight:700;font-size:1.15rem}
.place .latest{color:var(--muted)}
.entries{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4rem;padding:2.5rem 0 1rem}
.entry{border:1px solid var(--ink);outline:3px double var(--ink);outline-offset:3px;padding:1.2rem;background:#fff;margin:6px;display:flex;flex-direction:column}
.entry h3{margin:0 0 .4rem;font-size:1.1rem}
.entry .fig b{font-size:2.6rem;font-weight:300;display:block;line-height:1}
.entry .fig span{font-size:.85rem;color:var(--muted)}
.entry p{margin:.5rem 0}
.entry .go{margin-top:auto;font-weight:700}
.ai-slot{margin:1.5rem 0;border:1px dashed var(--ink);background:repeating-linear-gradient(0deg,var(--sea) 0 18px,#d3e2ea 18px 19px);display:flex;align-items:flex-end;padding:1rem}
.ai-slot figcaption{background:var(--paper);border:1px solid var(--ink);padding:.8rem 1rem;max-width:44rem;font-size:.9rem}
.ai-label{display:block;color:var(--coral)}.ai-kind{display:block;font-size:.78rem;color:var(--muted)}.ai-prompt{display:block;margin-top:.3rem}
.foot{border-top:1px solid var(--sea2)}
.detail-head{display:grid;grid-template-columns:minmax(0,1fr) 18rem;gap:2rem;align-items:start;padding:1.5rem 0}
.study{border-top:1.5px solid var(--ink);padding-top:1rem}
.study .total b{font-size:4rem;font-weight:300;line-height:1;color:var(--coral)}
.counts{border:1px solid var(--ink)}
.counts li{padding:.6rem .8rem;border-right:1px solid var(--sea2);font-size:.85rem}
.counts b{font-size:1.6rem;font-weight:300}
.counts .hot b{color:var(--coral);font-weight:600}
.sub{color:var(--muted)}
table{font-size:.88rem;background:#fff}
th{border-bottom:1.5px solid var(--ink);font-size:.8rem}
td{border-bottom:1px solid var(--sea2)}
td.num .ppm{font-weight:700;color:var(--coral)}
.notice{border:1px solid var(--ink);padding:.6rem 1rem;background:#fff;max-width:64ch}
.eyebrow{font-weight:700;color:var(--muted);margin:2rem 0 .2rem}
@media (max-width:900px){.hero,.detail-head{grid-template-columns:1fr}.entries{grid-template-columns:1fr}}
@media (max-width:640px){.hooks li{grid-template-columns:1fr;gap:.1rem}.cartouche{padding:1.2rem}}
""" + map_css(land="#f4eedc", coast="#b9b29a", low="#a9bed8", mid="#4f74a6", high="#14284a", none="#fbf9f3",
              ink="#14284a", halo="#dde9ef", font='"Avenir Next",Avenir,"Gill Sans","Segoe UI",sans-serif')


def atlas_home():
    dots = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    inset = M.map_svg(cls="inset", view=PH_VIEW, only=["Philippines"], labels=False,
                      title="Inset map of the Philippines")
    body = f"""{header('<span class="rose" aria-hidden="true"></span>')}
<main id="main">
<div class="chart"><div class="wrap">
<section class="hero" aria-labelledby="h1">
<div class="cartouche">
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
{hooks_list()}
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<aside class="note" aria-labelledby="note">
<h2 id="note">{e(H["spot_kicker"])}</h2>
{inset}
<p class="inset-cap">Philippines, the country of the 2023 study.</p>
<span class="ppm">78,000 <small>ppm, one yellow spray sample labelled “Lead Free”</small></span>
<p>{e(H["spot_note"])}</p>
<p><span class="count">{e(H["spot_count"])}</span> {e(H["spot_count_text"])}</p>
<div class="dots" aria-hidden="true">{dots}</div>
<p class="key"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p>
<p>{a(*H["spot_link"])}</p>
</aside>
</section>
{explorer()}
</div></div>
<div class="wrap">
<div class="entries">{entries()}</div>
{ai_slot("Aerial photograph looking straight down on the corrugated rooftops and open stalls of a coastal hardware market, tables of colourful unbranded paint tins catching late-afternoon light, a harbour edge visible, no logos, no readable text, no people visible.", ratio="24 / 7")}
<p>{a("Open the Philippines chart and a brand page", "philippines.html", "button")}</p>
</div>
</main>
{footer()}"""
    return page("Lead Paint Ledger · Nautical atlas", "style.css", body)


def atlas_detail():
    inset = M.map_svg(cls="inset", view=PH_VIEW, only=["Philippines"], labels=False, title="Inset map of the Philippines")
    body = f"""{header('<span class="rose" aria-hidden="true"></span>')}
<main id="main"><div class="wrap">
<p>{a("← Back to the overview", "index.html")}</p>
<h1>Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article class="cartouche" id="philippines" aria-labelledby="ph">
<div class="detail-head">
<div><h2 id="ph">{e(PH["country"])}</h2>
<p><b>{e(PH["limit"])}</b> · {a(PH["effective"], PH["law_url"])}</p>
{ph_context()}
{ph_study_block()}</div>
<div>{inset}<p class="inset-cap">Inset: the Philippines.</p></div>
</div>
{ph_brands()}
</article>
{brand_block()}
{ai_slot("Overhead photograph of one dented, unbranded yellow aerosol paint can lying on weathered harbour planks beside a coil of rope, soft overcast light, muted sea-blue and sand tones, no logos, no readable text, no people.", ratio="24 / 7")}
</div></main>
{footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Nautical atlas", "style.css", body)


# ================================================================ 5. public bulletin

BULLETIN_CSS = BASE + """
:root{--ink:#1a1a1a;--paper:#ffffff;--orange:#ff6a13;--orange-soft:#ffe1cc;--grey:#5c5c5c;--line:#d6d6d6;
--narrow:"Arial Narrow","Helvetica Neue Condensed","Roboto Condensed","Aptos Narrow","Arial",sans-serif;--sans:system-ui,"Segoe UI",Roboto,Arial,sans-serif}
html{background:var(--paper);color:var(--ink);font:400 1rem/1.55 var(--sans)}
a{color:var(--ink);text-decoration-thickness:2px;text-underline-offset:.18em}
:focus-visible{outline:4px solid var(--ink);outline-offset:2px;box-shadow:0 0 0 8px var(--orange)}
header.top{background:var(--ink);color:#fff}
header.top a{color:#fff}
.wordmark{font:700 1.15rem var(--narrow);text-transform:uppercase;letter-spacing:.04em;border:2px solid #fff;border-radius:6px;padding:.25rem .6rem}
header.top nav a{font:700 .9rem var(--narrow);text-transform:uppercase;letter-spacing:.03em;text-decoration:none}
header.top nav a:hover{color:var(--orange)}
.hero{padding:2rem 0 1rem}
.kicker{font:700 1rem var(--narrow);text-transform:uppercase;letter-spacing:.06em;margin:0 0 .5rem}
h1{font:700 clamp(2.8rem,8vw,6.2rem)/.92 var(--narrow);text-transform:uppercase;letter-spacing:-.01em;margin:0 0 1.2rem;max-width:14ch}
.deck{font-size:1.25rem;font-weight:600;max-width:46ch;margin:0 0 1.5rem}
.plates{display:grid;grid-template-columns:1.4fr 1fr;gap:0;border:4px solid var(--ink);margin:0 0 1.5rem}
.plate{padding:1.2rem 1.4rem;display:flex;gap:1.2rem;align-items:center}
.plate.hot{background:var(--orange)}
.plate.cool{background:#fff;border-left:4px solid var(--ink)}
.plate .big{font:700 clamp(3rem,7vw,5.4rem)/.9 var(--narrow)}
.plate .big small{display:block;font-size:1.05rem;text-transform:uppercase;letter-spacing:.05em;margin-top:.4rem}
.tri{flex:none;width:5.4rem;height:4.8rem;background:var(--ink);clip-path:polygon(50% 0,100% 100%,0 100%);display:grid;place-items:end center;padding-bottom:.5rem}
.tri span{font:700 1.4rem var(--narrow);color:var(--orange)}
.claimbar{background:repeating-linear-gradient(-45deg,var(--orange) 0 14px,var(--ink) 14px 28px);padding:8px;margin:0 0 1.5rem}
.claimbar p{background:#fff;margin:0;padding:.7rem 1rem;font-weight:600}
.hooks{list-style:none;padding:0;margin:0 0 1.5rem;border-top:4px solid var(--ink)}
.hooks li{display:grid;grid-template-columns:9rem 1fr;gap:1rem;padding:.8rem 0;border-bottom:1px solid var(--line)}
.hooks .when{font:700 1rem var(--narrow);text-transform:uppercase;background:var(--ink);color:#fff;padding:.2rem .5rem;align-self:start;text-align:center}
.hooks p{margin:0;max-width:64ch}
.button{display:inline-block;background:var(--orange);color:var(--ink);font:700 1.1rem var(--narrow);text-transform:uppercase;letter-spacing:.04em;padding:.8rem 1.3rem;text-decoration:none;border:3px solid var(--ink)}
.button:hover{background:var(--ink);color:#fff}
.tally{display:grid;grid-template-columns:repeat(23,1fr);gap:3px;max-width:34rem;margin:.6rem 0}
.tally span{aspect-ratio:1;border:2px solid var(--grey)}
.tally .a{background:var(--orange);border-color:var(--ink)}
.key{display:flex;gap:1.2rem;flex-wrap:wrap;font-size:.85rem;font-weight:600}
.key span::before{content:"";display:inline-block;width:.8rem;height:.8rem;background:var(--orange);border:2px solid var(--ink);margin-right:.35rem;vertical-align:-.1rem}
.key .u::before{background:#fff;border-color:var(--grey)}
.spot{border:4px solid var(--ink);padding:1.2rem 1.4rem;margin:0 0 1.5rem}
.spot h2{font:700 1.1rem var(--narrow);text-transform:uppercase;letter-spacing:.05em;margin:0}
.spot .count{font:700 2.6rem/1 var(--narrow)}
section{padding:1.5rem 0}
section > h2,#explore h2{font:700 clamp(2rem,4.5vw,3.2rem)/1 var(--narrow);text-transform:uppercase;margin:0 0 .5rem}
.intro{max-width:64ch;margin:0 0 1rem}
.entries{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border:4px solid var(--ink)}
.entry{background:var(--ink);color:#fff;padding:1.3rem;display:flex;flex-direction:column;border-right:4px solid #fff}
.entry:last-child{border-right:0}
.entry a{color:#fff}
.entry h3{font:700 1.4rem var(--narrow);text-transform:uppercase;margin:0 0 .6rem}
.entry .fig b{display:block;font:700 3.4rem/1 var(--narrow);color:var(--orange)}
.entry .fig span{font-size:.88rem}
.entry p{margin:.5rem 0}
.entry .go{margin-top:auto;font:700 1rem var(--narrow);text-transform:uppercase}
.filter label{font:700 1rem var(--narrow);text-transform:uppercase}
.filter input{border:3px solid var(--ink);background:#fff;color:var(--ink)}
.filter output{font-weight:600;color:var(--grey);font-size:.9rem}
.atlas{border:4px solid var(--ink);padding:.6rem}
.places{gap:0;border-top:4px solid var(--ink)}
.place{padding:.9rem 1rem;border-bottom:1px solid var(--line);border-right:1px solid var(--line)}
.place h3{font:700 1.5rem var(--narrow);text-transform:uppercase}
.place h3 a{text-decoration:none}
.place .latest b{background:var(--orange-soft)}
.ai-slot{margin:1.5rem 0;border:4px solid var(--ink);background:repeating-linear-gradient(-45deg,#fff 0 16px,#f0f0f0 16px 32px);display:flex;align-items:flex-end;padding:1rem}
.ai-slot figcaption{background:#fff;border:3px solid var(--ink);padding:.8rem 1rem;max-width:46rem;font-size:.9rem}
.ai-label{display:block;font:700 1.05rem var(--narrow);text-transform:uppercase}
.ai-kind{display:block;font-size:.8rem;color:var(--grey)}.ai-prompt{display:block;margin-top:.3rem}
.foot{background:var(--ink)}.foot a{color:#fff}
.sub{color:var(--grey)}
.board{border:4px solid var(--ink);padding:1.4rem}
.board h2{font:700 clamp(2.4rem,6vw,4.4rem)/.95 var(--narrow);text-transform:uppercase;margin:0}
.board .law{font:700 1.2rem var(--narrow);text-transform:uppercase;margin:.4rem 0 1rem}
.study .total b{font:700 clamp(4rem,10vw,7rem)/.9 var(--narrow)}
.study .total span{font:700 1.2rem var(--narrow);text-transform:uppercase}
.counts{border:4px solid var(--ink)}
.counts li{padding:.7rem .9rem;border-right:2px solid var(--ink);font-weight:600;font-size:.9rem}
.counts li:last-child{border-right:0}
.counts b{font:700 2.4rem/1 var(--narrow)}
.counts .hot{background:var(--orange)}
table{font-size:.9rem}
th{border-bottom:4px solid var(--ink);font:700 .95rem var(--narrow);text-transform:uppercase}
td{border-bottom:1px solid var(--line)}
td.num .ppm{font:700 1.3rem var(--narrow);background:var(--orange);padding:0 .3rem}
.notice{border:4px solid var(--ink);border-left-width:16px;padding:.7rem 1rem;max-width:64ch;font-weight:600}
.eyebrow{font:700 1rem var(--narrow);text-transform:uppercase;letter-spacing:.06em;margin:0}
.brand h2{font:700 clamp(2rem,5vw,3.4rem)/1 var(--narrow);text-transform:uppercase;margin:.2rem 0}
@media (max-width:900px){.entries{grid-template-columns:1fr}.entry{border-right:0;border-bottom:4px solid #fff}.plates{grid-template-columns:1fr}.plate.cool{border-left:0;border-top:4px solid var(--ink)}}
@media (max-width:640px){.hooks li{grid-template-columns:1fr;gap:.3rem}.hooks .when{justify-self:start}.tally{grid-template-columns:repeat(12,1fr)}.tri{width:4rem;height:3.6rem}.counts li{border-bottom:2px solid var(--ink)}}
""" + map_css(land="#e8e8e8", coast="#ffffff", low="#ffd2b0", mid="#ff8a3d", high="#c2410c", none="#ffffff",
              ink="#1a1a1a", halo="#ffffff", font='"Arial Narrow","Roboto Condensed",Arial,sans-serif')


def bulletin_home():
    tally = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    body = f"""{header()}
<main id="main"><div class="wrap">
<section class="hero" aria-labelledby="h1">
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
<div class="plates" role="group" aria-label="One yellow spray sample measured 78,000 ppm against a 90 ppm limit">
<div class="plate hot"><span class="tri" aria-hidden="true"><span>Pb</span></span><span class="big">78,000 ppm<small>One yellow spray sample, bought 2023</small></span></div>
<div class="plate cool"><span class="big">90 ppm<small>Limit in force at purchase</small></span></div>
</div>
<div class="claimbar"><p>{e(H["spot_note"])} {a(*H["spot_link"])}</p></div>
{hooks_list()}
{a(H["cta"][0], H["cta"][1], "button")}
</section>
<div class="spot"><h2>{e(H["spot_kicker"])}</h2>
<p><span class="count">{e(H["spot_count"])}</span> {e(H["spot_count_text"])}</p>
<div class="tally" aria-hidden="true">{tally}</div>
<p class="key"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p></div>
{ai_slot("Photograph of a blank orange-and-black safety notice board bolted to a weathered concrete wall next to a rolled-down hardware shop shutter, harsh midday sun and hard shadows, no readable text, no logos, no people.", ratio="24 / 7")}
<section aria-labelledby="go"><h2 id="go">Where to look</h2><div class="entries">{entries()}</div></section>
{explorer()}
<p>{a("Open the Philippines notice and a brand page", "philippines.html", "button")}</p>
</div></main>
{footer()}"""
    return page("Lead Paint Ledger · Public bulletin", "style.css", body)


def bulletin_detail():
    plates = """<div class="plates" role="group" aria-label="Two Sinag Paint Aerosol samples labelled Lead Free measured 13,000 and 78,000 ppm">
<div class="plate hot"><span class="tri" aria-hidden="true"><span>Pb</span></span><span class="big">78,000 ppm<small>Yellow · labelled “Lead Free”</small></span></div>
<div class="plate cool"><span class="big">13,000 ppm<small>Green · labelled “Lead Free”</small></span></div></div>"""
    body = f"""{header()}
<main id="main"><div class="wrap">
<p>{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:clamp(2.4rem,6vw,4rem)">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article class="board" id="philippines" aria-labelledby="ph">
<h2 id="ph">{e(PH["country"])}</h2>
<p class="law">{e(PH["limit"])} limit · {a(PH["effective"], PH["law_url"])}</p>
{ph_study_block()}
{ph_context()}
{ph_brands()}
</article>
{brand_block(plates)}
</div></main>
{footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Public bulletin", "style.css", body)


# ================================================================ 6. riso zine

RISO_CSS = BASE + """
:root{--paper:#efede4;--blue:#2f4ca3;--pink:#ff4fa7;--pink-soft:#ffc6e2;--over:#6b3d9a;
--display:"Cooper Black","Cooper Std","Rockwell Extra Bold","Arial Black",serif;--body:Georgia,"Times New Roman",serif}
html{background:var(--paper);color:var(--blue);font:400 1.02rem/1.6 var(--body)}
body{background-image:radial-gradient(#2f4ca30d 1px,transparent 1.2px);background-size:5px 5px}
a{color:var(--blue);text-decoration-thickness:2px;text-decoration-color:var(--pink);text-underline-offset:.2em}
a:hover{background:var(--pink-soft)}
:focus-visible{outline:3px dashed var(--blue);outline-offset:3px;background:var(--pink-soft)}
.wordmark{font:400 1.4rem var(--display);color:var(--blue);text-shadow:2px 2px 0 var(--pink)}
header.top nav a{font-weight:700;font-size:.92rem;text-decoration:none}
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:2.5rem;padding:1.5rem 0 2.5rem;align-items:center}
.kicker{display:inline-block;background:var(--blue);color:var(--paper);padding:.15rem .6rem;transform:rotate(-1.5deg);font-weight:700;font-size:.9rem;margin:0 0 1rem}
h1{font:400 clamp(2.6rem,6.4vw,5.2rem)/.95 var(--display);margin:0 0 1.2rem;text-shadow:4px 3px 0 var(--pink);max-width:12ch}
.deck{font-size:1.25rem;line-height:1.45;max-width:36ch;margin:0 0 1.5rem}
.hooks{list-style:none;padding:0;margin:0 0 1.6rem;display:grid;gap:.8rem}
.hooks li{background:var(--paper);border:2px solid var(--blue);padding:.8rem 1rem;box-shadow:5px 5px 0 var(--pink)}
.hooks li:nth-child(2){transform:rotate(.8deg)}
.hooks li:first-child{transform:rotate(-.6deg)}
.hooks .when{font:400 1.05rem var(--display);display:block}
.hooks p{margin:.2rem 0 0}
.button{display:inline-block;background:var(--blue);color:var(--paper);font:400 1.15rem var(--display);padding:.7rem 1.2rem;text-decoration:none;box-shadow:4px 4px 0 var(--pink)}
.button:hover{background:var(--over);color:var(--paper)}
.blob{position:relative;padding:2rem 1.6rem;border:2px solid var(--blue);background:var(--paper)}
.blob::before{content:"";position:absolute;right:-1.5rem;top:-1.5rem;width:13rem;height:13rem;border-radius:50%;background:radial-gradient(var(--pink) 34%,transparent 36%) 0 0/9px 9px;z-index:-1}
.blob .big{font:400 clamp(4rem,10vw,7rem)/.85 var(--display);display:block;text-shadow:5px 4px 0 var(--pink)}
.blob .big small{display:block;font:700 1rem var(--body);text-shadow:none;margin-top:.5rem}
.blob .claim{display:inline-block;background:var(--pink-soft);border:2px solid var(--blue);padding:.2rem .7rem;transform:rotate(-2deg);font-weight:700;margin:.8rem 0}
.dots{display:flex;flex-wrap:wrap;gap:5px;margin:.6rem 0}
.dots span{width:14px;height:14px;border-radius:50%;border:2px dotted var(--blue)}
.dots .a{background:var(--pink);border:2px solid var(--blue)}
.key{display:flex;gap:1rem;flex-wrap:wrap;font-size:.85rem;font-weight:700}
.key span::before{content:"";display:inline-block;width:.8rem;height:.8rem;border-radius:50%;background:var(--pink);border:2px solid var(--blue);margin-right:.3rem;vertical-align:-.1rem}
.key .u::before{background:none;border-style:dotted}
section{padding:1.8rem 0}
section > h2,#explore h2{font:400 clamp(2rem,4.4vw,3.2rem)/1 var(--display);margin:0 0 .6rem;text-shadow:3px 2px 0 var(--pink)}
.intro{max-width:60ch;margin:0 0 1rem}
.entries{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.8rem}
.entry{background:var(--paper);border:2px solid var(--blue);padding:1.2rem;box-shadow:7px 7px 0 var(--pink);display:flex;flex-direction:column}
.entry:nth-child(1){transform:rotate(-1.2deg)}.entry:nth-child(2){transform:rotate(.9deg)}.entry:nth-child(3){transform:rotate(-.5deg)}
.entry h3{font:400 1.4rem var(--display);margin:0 0 .4rem}
.entry .fig b{display:block;font:400 3.2rem/1 var(--display);text-shadow:3px 2px 0 var(--pink)}
.entry .fig span{font-size:.88rem;font-weight:700}
.entry p{margin:.5rem 0}
.entry .go{margin-top:auto;font-weight:700}
.filter label{font:400 1.1rem var(--display)}
.filter input{border:2px solid var(--blue);background:var(--paper);color:var(--blue);box-shadow:3px 3px 0 var(--pink)}
.filter output{font-weight:700;font-size:.9rem}
.atlas{border:2px solid var(--blue);padding:.8rem;background:var(--paper)}
.map .country path{filter:drop-shadow(3px 2px 0 #ff4fa7aa)}
.places{gap:1rem}
.place{border-top:3px solid var(--blue);padding-top:.6rem}
.place h3{font:400 1.4rem var(--display)}
.place h3 a{text-decoration:none}
.place .latest b{background:var(--pink-soft)}
.ai-slot{margin:1.5rem 0;border:2px solid var(--blue);background:radial-gradient(var(--pink) 30%,transparent 32%) 0 0/10px 10px,radial-gradient(#2f4ca355 30%,transparent 32%) 5px 5px/10px 10px;display:flex;align-items:flex-end;padding:1rem}
.ai-slot figcaption{background:var(--paper);border:2px solid var(--blue);padding:.8rem 1rem;max-width:44rem;font-size:.92rem;box-shadow:4px 4px 0 var(--pink)}
.ai-label{display:block;font:400 1.1rem var(--display)}.ai-kind{display:block;font-size:.8rem;font-weight:700}.ai-prompt{display:block;margin-top:.3rem}
.spread{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:2.5rem;border:2px solid var(--blue);padding:1.6rem;background:var(--paper)}
.spread h2{font:400 clamp(2.4rem,5vw,3.6rem)/1 var(--display);margin:0;text-shadow:3px 2px 0 var(--pink)}
.study .total b{font:400 clamp(4.5rem,11vw,7.5rem)/.85 var(--display);text-shadow:5px 4px 0 var(--pink)}
.study .total span{font-weight:700;display:block}
.counts{gap:.6rem}
.counts li{border:2px solid var(--blue);padding:.5rem .7rem;font-size:.85rem;font-weight:700}
.counts b{font:400 1.8rem var(--display)}
.counts .hot{background:var(--pink-soft)}
table{font-size:.88rem}
th{border-bottom:3px solid var(--blue);font-size:.85rem}
td{border-bottom:2px dotted var(--blue)}
td.num .ppm{font:400 1.15rem var(--display);background:var(--pink-soft);padding:0 .2rem}
.notice{border:2px dashed var(--blue);padding:.7rem 1rem;max-width:62ch;font-weight:700}
.eyebrow{display:inline-block;background:var(--blue);color:var(--paper);padding:.1rem .6rem;font-weight:700;margin:2rem 0 .3rem}
.brand h2{font:400 clamp(2rem,5vw,3.2rem)/1 var(--display);margin:.2rem 0;text-shadow:3px 2px 0 var(--pink)}
@media (max-width:900px){.hero,.spread{grid-template-columns:1fr}.entries{grid-template-columns:1fr}}
@media (max-width:640px){.blob::before{width:8rem;height:8rem;right:-.5rem}}
""" + map_css(land="#c9d3ee", coast="#efede4", low="#ffc6e2", mid="#ff8dc6", high="#ff4fa7", none="#efede4",
              ink="#2f4ca3", halo="#efede4", font='"Cooper Black","Rockwell Extra Bold","Arial Black",serif',
              value_font="Georgia,serif", dot="#efede4")


def riso_home():
    dots = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    body = f"""{header()}
<main id="main"><div class="wrap">
<section class="hero" aria-labelledby="h1">
<div>
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
{hooks_list()}
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<div class="blob">
<p style="font-weight:700;margin:0 0 .4rem">{e(H["spot_kicker"])}</p>
<span class="big">78,000<small>ppm in one yellow spray sample</small></span>
<span class="claim">The can said “Lead Free”</span>
<p>{e(H["spot_note"])}</p>
<p><b style="font:400 1.6rem var(--display)">{e(H["spot_count"])}</b> {e(H["spot_count_text"])}</p>
<div class="dots" aria-hidden="true">{dots}</div>
<p class="key"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p>
<p>{a(*H["spot_link"])}</p>
</div>
</section>
{ai_slot("Two-colour risograph-style illustration in fluorescent pink and medium blue: an unbranded paint can tipping over with a halftone splash spreading across the page, grainy paper texture, slight misregistration between the two inks, no logos, no text, no people.", ratio="24 / 7")}
<section aria-labelledby="go"><h2 id="go">Pick a page</h2><div class="entries">{entries()}</div></section>
{explorer()}
<p>{a("Open the Philippines spread and a brand page", "philippines.html", "button")}</p>
</div></main>
{footer()}"""
    return page("Lead Paint Ledger · Riso zine", "style.css", body)


def riso_detail():
    body = f"""{header()}
<main id="main"><div class="wrap">
<p>{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:clamp(2.4rem,6vw,4rem)">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article class="spread" id="philippines" aria-labelledby="ph">
<div><h2 id="ph">{e(PH["country"])}</h2>
<p><b>{e(PH["limit"])}</b> · {a(PH["effective"], PH["law_url"])}</p>
{ph_context()}
{ai_slot("Risograph-style collage in fluorescent pink and blue: torn paint swatch scraps, a hand-drawn calendar page with no numbers, and a small magnifying glass, grainy halftone texture, no logos, no text, no people.", ratio="4 / 3")}</div>
<div>{ph_study_block()}</div>
</article>
{ph_brands()}
{brand_block()}
</div></main>
{footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Riso zine", "style.css", body)


# ================================================================ 7. exhibition

EXHIBIT_CSS = BASE + """
:root{--wall:#fafaf8;--ink:#232323;--grey:#5e5e5e;--plinth:#e9e8e4;--line:#d4d3cf;--oxide:#8c2f1b;
--sans:"Helvetica Neue",Helvetica,Arial,system-ui,sans-serif}
html{background:var(--wall);color:var(--ink);font:300 1.02rem/1.65 var(--sans)}
b,strong{font-weight:600}
a{color:var(--ink);text-decoration-thickness:1px;text-underline-offset:.25em}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:2px solid var(--ink);outline-offset:4px}
.wrap{max-width:1240px;padding:0 2rem}
.wordmark{font-weight:600;font-size:1rem;color:var(--ink);letter-spacing:.01em}
header.top nav a{font-size:.85rem;text-decoration:none;color:var(--grey)}
header.top nav a:hover{color:var(--ink)}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:4rem;padding:4rem 0 3rem;align-items:start}
.kicker{font-size:.85rem;color:var(--grey);margin:0 0 1.5rem}
h1{font-weight:200;font-size:clamp(2.6rem,5.4vw,4.6rem);line-height:1.02;letter-spacing:-.03em;margin:0 0 1.6rem}
.deck{font-size:1.2rem;line-height:1.5;margin:0 0 2rem;max-width:34ch}
.hooks{list-style:none;padding:0;margin:0 0 2rem}
.hooks li{padding:1rem 0;border-top:1px solid var(--line)}
.hooks .when{display:block;font-size:.8rem;color:var(--grey);font-weight:500}
.hooks p{margin:.2rem 0 0;max-width:46ch}
.button{display:inline-block;border-bottom:1px solid var(--ink);text-decoration:none;font-weight:500;padding:.2rem 0}
.vitrine{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:2rem;align-items:end}
.label{background:#fff;border:1px solid var(--line);padding:1.2rem 1.3rem;font-size:.88rem;line-height:1.55}
.label h2{font-size:1.05rem;font-weight:600;margin:0}
.label .medium{color:var(--grey);margin:.1rem 0 .8rem}
.label .reading{font-size:2.4rem;font-weight:200;line-height:1;margin:.6rem 0 .2rem;letter-spacing:-.02em}
.label .reading small{font-size:.85rem;font-weight:400;letter-spacing:0;color:var(--grey);display:block;margin-top:.3rem}
.label p{margin:.5rem 0}
.room{margin-top:2rem;padding-top:1rem;border-top:1px solid var(--line)}
.room .count{font-size:1.4rem;font-weight:200}
.ticks{display:grid;grid-template-columns:repeat(46,1fr);gap:2px;height:2.2rem;margin:.6rem 0}
.ticks span{border-left:1px solid var(--line)}
.ticks .a{border-left:3px solid var(--oxide)}
.key{display:flex;gap:1.4rem;font-size:.8rem;color:var(--grey);flex-wrap:wrap}
.key span::before{content:"";display:inline-block;width:3px;height:.9rem;background:var(--oxide);margin-right:.4rem;vertical-align:-.15rem}
.key .u::before{width:1px;background:var(--grey)}
section{padding:3rem 0;border-top:1px solid var(--line)}
section > h2,#explore h2{font-weight:200;font-size:clamp(1.9rem,3.6vw,2.8rem);letter-spacing:-.02em;margin:0 0 .6rem}
.intro{max-width:56ch;margin:0 0 1.5rem;color:var(--grey)}
.entries{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2.5rem}
.entry{display:flex;flex-direction:column;border-top:2px solid var(--ink);padding-top:1rem}
.entry h3{font-weight:600;font-size:1.05rem;margin:0 0 .6rem}
.entry .fig b{display:block;font-size:3rem;font-weight:200;line-height:1;letter-spacing:-.03em}
.entry .fig span{font-size:.85rem;color:var(--grey)}
.entry p{margin:.5rem 0;font-size:.95rem}
.entry .go{margin-top:auto;font-weight:500}
.filter label{font-weight:500;font-size:.9rem}
.filter input{border:0;border-bottom:1px solid var(--ink);background:transparent;color:var(--ink);padding-left:0}
.filter output{font-size:.85rem;color:var(--grey)}
.atlas{background:#fff;border:1px solid var(--line);padding:1.5rem}
.places{gap:0 2.5rem}
.place{padding:1rem 0;border-top:1px solid var(--line)}
.place h3{font-weight:600;font-size:1rem}
.place h3 a{text-decoration:none}
.place p{font-size:.9rem;color:var(--grey)}
.place .latest b{color:var(--ink)}
.ai-slot{margin:0;background:linear-gradient(180deg,#f2f2ef,#e3e2de);border:1px solid var(--line);display:flex;align-items:flex-end;padding:1.2rem;box-shadow:inset 0 -40px 60px -40px #0000001f}
.ai-slot figcaption{background:#fffffff2;padding:.9rem 1rem;max-width:42rem;font-size:.86rem;border:1px solid var(--line)}
.ai-label{display:block;font-weight:600}.ai-kind{display:block;font-size:.78rem;color:var(--grey)}.ai-prompt{display:block;margin-top:.3rem}
.foot{border-top:1px solid var(--line);font-size:.85rem}
.sub{color:var(--grey)}
.panel{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:3rem}
.panel h2{font-weight:200;font-size:clamp(2.2rem,4.5vw,3.4rem);letter-spacing:-.03em;margin:0}
.line{position:relative;height:4rem;border-bottom:1px solid var(--ink);margin:1.5rem 0 2.5rem}
.line .pin{position:absolute;bottom:-.35rem;width:.7rem;height:.7rem;border-radius:50%;background:var(--ink);transform:translateX(-50%)}
.line .pin.hot{background:var(--oxide)}
.line .cap{position:absolute;bottom:.9rem;font-size:.8rem;white-space:nowrap}
.line .cap.end{transform:translateX(-100%)}
.line .yr{position:absolute;bottom:-1.6rem;transform:translateX(-50%);font-size:.75rem;color:var(--grey)}
.study .total b{font-size:clamp(4rem,9vw,6.5rem);font-weight:200;line-height:.9;letter-spacing:-.04em}
.study .total span{display:block;color:var(--grey)}
.counts li{border-top:1px solid var(--ink);padding:.5rem .8rem .5rem 0;font-size:.85rem;color:var(--grey)}
.counts b{font-size:1.8rem;font-weight:200;color:var(--ink)}
.counts .hot b{color:var(--oxide);font-weight:400}
table{font-size:.88rem}
th{font-weight:600;border-bottom:1px solid var(--ink);font-size:.8rem}
td{border-bottom:1px solid var(--line)}
td.num .ppm{font-size:1.15rem;font-weight:400}
.notice{border-left:2px solid var(--ink);padding:.3rem 0 .3rem 1rem;max-width:60ch}
.eyebrow{font-size:.85rem;color:var(--grey);margin:0}
.brand h2{font-weight:200;font-size:clamp(2rem,4vw,3rem);letter-spacing:-.02em;margin:.2rem 0}
.labels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.5rem;margin:1.5rem 0}
@media (max-width:980px){.hero,.panel{grid-template-columns:1fr;gap:2rem}.vitrine{grid-template-columns:1fr}.entries{grid-template-columns:1fr}.labels{grid-template-columns:1fr}}
@media (max-width:640px){.wrap{padding:0 1.25rem}.hero{padding-top:2rem}.ticks{height:1.6rem}.line{height:5.4rem}.line .cap:not(.end){bottom:2.6rem}}
""" + map_css(land="#f4f3f0", coast="#cfcdc7", low="#d9d7d2", mid="#a9a69f", high="#5e5b55", none="#ffffff",
              ink="#232323", halo="#ffffff", font='"Helvetica Neue",Helvetica,Arial,sans-serif')


def object_label(s, heading_tag="h3"):
    claim = f'<p>Label printed on the can: “{a(*s["claim"])}”</p>' if s["claim"] else ""
    return f"""<div class="label"><{heading_tag}>{e(s["brand"])} ({e(s["colour"].lower())})</{heading_tag}>
<p class="medium">One sample · {e(s["type"])} paint · {e(s["place"])} · {e(s["when"])}</p>
<p class="reading">{e(s["ppm"])}<small>{e(s["status"])}</small></p>
{claim}<p>{e(s["ngo"])}. Lab: {e(s["lab"])}.</p><p>{a("Source: " + s["page"], s["url"])}</p></div>"""


def exhibit_home():
    ticks = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    body = f"""{header()}
<main id="main"><div class="wrap">
<section class="hero" aria-labelledby="h1" style="border-top:0">
<div>
<p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p>
{hooks_list()}
{a(H["cta"][0], H["cta"][1], "button")}
</div>
<div>
<div class="vitrine">
{ai_slot("Museum product photograph: a single unbranded yellow aerosol paint can with a blank white label standing alone inside a glass vitrine on a white plinth, soft gallery spotlight from above, clean pale wall behind, gentle reflections on the glass, no logos, no readable text, no people.", ratio="4 / 5")}
<div class="label"><h2>Sinag Paint Aerosol (yellow)</h2>
<p class="medium">Spray paint · manufactured May 2022 · bought 2023</p>
<p>Label printed on the can: “Lead Free”</p>
<p class="reading">78,000 ppm<small>measured by SGS Forensic Laboratories, against a 90 ppm limit</small></p>
<p>{a(*H["spot_link"])}</p></div>
</div>
<div class="room"><p class="sub">{e(H["spot_kicker"])}</p>
<p><span class="count">{e(H["spot_count"])}</span> {e(H["spot_count_text"])}</p>
<div class="ticks" aria-hidden="true">{ticks}</div>
<p class="key"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p>
<p class="sub">{e(H["spot_note"])}</p></div>
</div>
</section>
<section aria-labelledby="go"><h2 id="go">Three ways in</h2><div class="entries">{entries()}</div></section>
{explorer()}
<p style="padding-bottom:2rem">{a("Open the Philippines panel and a brand page", "philippines.html", "button")}</p>
</div></main>
{footer()}"""
    return page("Lead Paint Ledger · Exhibition", "style.css", body)


def exhibit_detail():
    pos = lambda y: 100 * (y - 2016) / 8  # noqa: E731
    years = "".join(f'<span class="yr" style="left:{pos(y)}%">{y}</span>' for y in range(2017, 2024))
    labels = "".join(object_label(s) for s in C.BRAND_SAMPLES)
    body = f"""{header()}
<main id="main"><div class="wrap">
<p style="padding-top:1.5rem">{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:clamp(2.4rem,5vw,3.6rem)">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<article id="philippines" aria-labelledby="ph">
<section class="panel" style="border-top:1px solid var(--ink)">
<div><h2 id="ph">{e(PH["country"])}</h2><p>{e(PH["limit"])} · {a(PH["effective"], PH["law_url"])}</p>{ph_context()}</div>
<div>
<div class="line" role="img" aria-label="Timeline: the limit took effect on 1 January 2017; the 2023 study bought paint in May to July 2023.">
{years}<span class="pin" style="left:{pos(2017)}%"></span><span class="cap" style="left:{pos(2017)}%">Limit in force, 1 January 2017</span>
<span class="pin hot" style="left:{pos(2023.45)}%"></span><span class="cap end" style="left:{pos(2023.45)}%">Paint bought, May–July 2023</span></div>
{ph_study_block()}
{ph_brands()}
</div></section></article>
{brand_block(f'<div class="labels">{labels}</div>')}
</div></main>
{footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Exhibition", "style.css", body)


# ================================================================ 8. account ledger

LEDGER_CSS = BASE + """
:root{--paper:#f1f6ec;--rule:#a9cdb0;--rule-strong:#2e6b45;--ink:#1b2440;--red:#b3261e;--muted:#3f4b5e;
--serif:"Baskerville Old Face","Libre Baskerville",Baskerville,"Book Antiqua",Georgia,serif}
html{background:#dfe8d8;color:var(--ink);font:400 1.02rem/1.6 var(--serif)}
body{font-variant-numeric:tabular-nums lining-nums}
a{color:var(--ink);text-decoration-color:var(--rule-strong);text-underline-offset:.2em}
a:hover{color:var(--red)}
:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.book{background:var(--paper) repeating-linear-gradient(transparent 0 1.85rem,var(--rule) 1.85rem calc(1.85rem + 1px));border-left:1px solid var(--rule-strong);border-right:1px solid var(--rule-strong);box-shadow:0 0 0 6px #e8efe2,0 14px 40px -24px #1b244055}
header.top{background:var(--rule-strong);color:#fff}
header.top a{color:#fff}
.wordmark{font-size:1.25rem;font-weight:700}
header.top nav a{font-size:.9rem;text-decoration:none}
header.top nav a:hover{text-decoration:underline}
.pagehead{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1rem 2rem;align-items:end;padding:2rem 0 1rem;border-bottom:3px double var(--red)}
.kicker{margin:0 0 .4rem;color:var(--muted);font-style:italic}
h1{font-size:clamp(2.2rem,5vw,4rem);line-height:1.05;margin:0;font-weight:700;letter-spacing:-.01em;max-width:16ch}
.deck{font-size:1.2rem;max-width:40ch;margin:.6rem 0 0}
.balance{border:1px solid var(--rule-strong);background:#fff;padding:.9rem 1.1rem;text-align:right;min-width:15rem}
.balance .lbl{font-size:.85rem;color:var(--muted)}
.balance b{display:block;font-size:2.8rem;line-height:1;color:var(--red)}
.balance small{display:block;font-size:.85rem}
.entries-table{width:100%;border-collapse:collapse;margin:0 0 1.4rem}
.entries-table th{font-size:.8rem;font-weight:700;color:var(--rule-strong);border-bottom:2px solid var(--rule-strong);padding:.5rem .6rem}
.entries-table td{border-bottom:1px solid var(--rule);padding:.6rem;vertical-align:top}
.entries-table td:first-child{border-right:3px double var(--red);white-space:nowrap;width:8.5rem;font-weight:700}
.entries-table td.amt{text-align:right;white-space:nowrap;border-left:1px solid var(--rule);font-size:1.15rem;width:10rem}
.entries-table td.amt.red{color:var(--red);font-weight:700}
.entries-table td.amt small{display:block;font-size:.78rem;color:var(--muted);font-weight:400}
.button{display:inline-block;background:var(--rule-strong);color:#fff;padding:.6rem 1.1rem;text-decoration:none;font-weight:700}
.button:hover{background:var(--ink);color:#fff}
section{padding:1.8rem 0}
section > h2,#explore h2{font-size:clamp(1.7rem,3.4vw,2.4rem);margin:0 0 .4rem;border-bottom:3px double var(--red);padding-bottom:.3rem}
.intro{max-width:62ch;margin:.6rem 0 1rem}
.entries{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border:1px solid var(--rule-strong);background:#fff}
.entry{padding:1rem 1.1rem;border-right:1px solid var(--rule);display:flex;flex-direction:column}
.entry:last-child{border-right:0}
.entry h3{margin:0 0 .5rem;font-size:1.1rem;color:var(--rule-strong)}
.entry .fig b{display:block;font-size:2.6rem;line-height:1;text-align:right;border-bottom:3px double var(--ink);padding-bottom:.2rem}
.entry .fig span{display:block;text-align:right;font-size:.85rem;color:var(--muted)}
.entry p{margin:.5rem 0}
.entry .go{margin-top:auto;font-weight:700}
.filter label{font-weight:700}
.filter input{border:1px solid var(--rule-strong);background:#fff;color:var(--ink)}
.filter output{color:var(--muted);font-size:.9rem;font-style:italic}
.atlas{background:#fff;border:1px solid var(--rule-strong);padding:.8rem;background-image:repeating-linear-gradient(90deg,transparent 0 40px,#e3eee0 40px 41px)}
.places{gap:0;border:1px solid var(--rule-strong);background:#fff}
.place{padding:.8rem 1rem;border-bottom:1px solid var(--rule);border-right:1px solid var(--rule)}
.place h3{font-size:1.15rem}
.place .latest b{color:var(--red)}
.ai-slot{margin:1.5rem 0;border:1px solid var(--rule-strong);background:var(--paper) repeating-linear-gradient(90deg,transparent 0 60px,var(--rule) 60px 61px);display:flex;align-items:flex-end;padding:1rem}
.ai-slot figcaption{background:#fff;border:1px solid var(--rule-strong);padding:.8rem 1rem;max-width:44rem;font-size:.92rem}
.ai-label{display:block;color:var(--red)}.ai-kind{display:block;font-size:.8rem;color:var(--muted);font-style:italic}.ai-prompt{display:block;margin-top:.3rem}
.foot{background:var(--rule-strong)}.foot a{color:#fff}
.sub{color:var(--muted)}
.dots{display:flex;flex-wrap:wrap;gap:3px;margin:.4rem 0}
.dots span{width:11px;height:11px;border:1px solid var(--muted)}
.dots .a{background:var(--red);border-color:var(--red)}
.key{display:flex;gap:1rem;flex-wrap:wrap;font-size:.85rem}
.key span::before{content:"";display:inline-block;width:.75rem;height:.75rem;background:var(--red);margin-right:.35rem;vertical-align:-.05rem}
.key .u::before{background:none;border:1px solid var(--muted)}
.study .total b{font-size:3.6rem;line-height:1;color:var(--red)}
.counts{border:1px solid var(--rule-strong);background:#fff}
.counts li{padding:.6rem .8rem;border-right:1px solid var(--rule);text-align:right;font-size:.85rem}
.counts b{font-size:1.8rem}
.counts .hot b{color:var(--red)}
table{font-size:.9rem;background:#fff}
th{border-bottom:2px solid var(--rule-strong);font-size:.82rem;color:var(--rule-strong)}
td{border-bottom:1px solid var(--rule)}
td.num{text-align:right}
td.num .ppm{color:var(--red);font-weight:700;font-size:1.1rem}
.notice{border:1px solid var(--red);background:#fff;padding:.6rem 1rem;max-width:64ch}
.eyebrow{color:var(--muted);font-style:italic;margin:1rem 0 0}
.brand h2{font-size:clamp(1.8rem,4vw,2.6rem);margin:.1rem 0}
@media (max-width:900px){.pagehead{grid-template-columns:1fr}.balance{text-align:left}.entries{grid-template-columns:1fr}.entry{border-right:0;border-bottom:1px solid var(--rule)}}
@media (max-width:640px){
 .entries-table,.entries-table tbody,.entries-table tr,.entries-table td{display:block}
 .entries-table thead{position:absolute;left:-9999px}
 .entries-table td:first-child{border-right:0;border-bottom:0;padding-bottom:0;color:var(--red)}
 .entries-table td.amt{text-align:left;border-left:0;width:auto}
}
""" + map_css(land="#e3eedf", coast="#a9cdb0", low="#f2c9c4", mid="#db7a70", high="#b3261e", none="#ffffff",
              ink="#1b2440", halo="#ffffff", font='"Baskerville Old Face",Baskerville,Georgia,serif')


def ledger_home():
    dots = '<span class="a"></span>' * H["spot_above"] + "<span></span>" * H["spot_unresolved"]
    rows = f"""<table class="entries-table"><caption class="sub" style="font-weight:400;font-style:italic">Dated entries</caption>
<thead><tr><th scope="col">Date</th><th scope="col">Entry</th><th scope="col" style="text-align:right">Figure</th></tr></thead><tbody>
<tr><td>Year-end 2020</td><td>{e(H["unep"])} {a(*H["unep_link"])}</td><td class="amt">79 countries<small>41%</small></td></tr>
<tr><td>16 Jan 2024</td><td>{e(H["who"])} {a(*H["who_link"])}</td><td class="amt">48%<small>of countries</small></td></tr>
<tr><td>May–Jul 2023</td><td>Philippines: {e(H["spot_count"])} {e(H["spot_count_text"])}<div class="dots" aria-hidden="true">{dots}</div><p class="key"><span>Confirmed above 90 ppm</span><span class="u">Unresolved</span></p></td><td class="amt red">20 of 46<small>26 unresolved</small></td></tr>
<tr><td>Bought 2023</td><td>{e(H["spot_note"])} {a(*H["spot_link"])}</td><td class="amt red">78,000 ppm<small>label: “Lead Free”</small></td></tr>
</tbody></table>"""
    body = f"""{header()}
<main id="main"><div class="wrap book">
<div class="pagehead">
<div><p class="kicker">{e(H["kicker"])}</p>
<h1 id="h1">{e(H["title"])}</h1>
<p class="deck">{e(H["deck"])}</p></div>
<div class="balance"><span class="lbl">One yellow spray sample, Philippines 2023</span><b>78,000 ppm</b><small>against a 90 ppm limit</small></div>
</div>
{rows}
<p>{a(H["cta"][0], H["cta"][1], "button")}</p>
<section aria-labelledby="go"><h2 id="go">Accounts</h2><div class="entries">{entries()}</div></section>
{ai_slot("Overhead photograph of an open old accounting ledger with pale green ruled columns, a fountain pen resting across it and one small yellow paint swatch chip lying on the page, soft daylight, handwriting blurred and unreadable, no logos, no people.", ratio="24 / 7")}
{explorer()}
<p style="padding-bottom:2rem">{a("Open the Philippines account and a brand page", "philippines.html", "button")}</p>
</div></main>
{footer()}"""
    return page("Lead Paint Ledger · Account ledger", "style.css", body)


def ledger_detail():
    rows = f"""<table class="entries-table"><caption class="sub" style="font-weight:400;font-style:italic">Philippines entries</caption>
<thead><tr><th scope="col">Date</th><th scope="col">Entry</th><th scope="col" style="text-align:right">Figure</th></tr></thead><tbody>
<tr><td>1 Jan 2017</td><td>{a(PH["effective"], PH["law_url"])} for decorative paints.</td><td class="amt">90 ppm<small>limit</small></td></tr>
<tr><td>May–Jul 2023</td><td>{a(PH["study"], PH["study_url"])}: paint bought. {e(PH["phase"])}.</td><td class="amt">9<small>samples</small></td></tr>
<tr><td></td><td>{e(PH["counts"])}</td><td class="amt red">2 / 9<small>{e(PH["total_text"])}</small></td></tr>
</tbody></table>"""
    body = f"""{header()}
<main id="main"><div class="wrap book">
<p style="padding-top:1rem">{a("← Back to the overview", "index.html")}</p>
<h1 style="font-size:clamp(2.2rem,5vw,3.4rem)">Law vs reality</h1>
<p class="intro">{e(C.TIMELINE_INTRO)}</p>
<section id="philippines" aria-labelledby="ph"><h2 id="ph">{e(PH["country"])} · {e(PH["limit"])}</h2>
{rows}
{ph_study_block()}
{ph_context()}
{ph_brands()}
</section>
{brand_block()}
</div></main>
{footer()}"""
    return page("Philippines and Sinag Paint Aerosol · Account ledger", "style.css", body)


DIRECTIONS = {
    "atlas": (ATLAS_CSS, atlas_home, atlas_detail),
    "bulletin": (BULLETIN_CSS, bulletin_home, bulletin_detail),
    "riso": (RISO_CSS, riso_home, riso_detail),
    "exhibition": (EXHIBIT_CSS, exhibit_home, exhibit_detail),
    "account-ledger": (LEDGER_CSS, ledger_home, ledger_detail),
}
