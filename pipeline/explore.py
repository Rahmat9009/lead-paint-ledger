"""Generate the consumer lookup and its evidence from the same laboratory rows."""
from datetime import date
from decimal import Decimal
from html import escape as esc
import json
from pathlib import Path
import re
from urllib.parse import urlencode

from pipeline import navigation as nav
from pipeline.analyze import label_vs_lab


def countries(samples):
    return sorted({s["country"] for s in samples})


def route(**query):
    return nav.SEARCH.href + "?" + esc(urlencode(query))


# Interpret only recognisable colour families. The names in the reports are
# retained verbatim, including where we cannot infer a colour.
PALETTE = {
    "yellow": "#f1bd12", "lemon yellow": "#f5d91e", "golden yellow": "#e9a517",
    "green": "#248452", "mint green": "#84c3a0", "white": "#f8f7ef",
    "red": "#c53526", "red oxide": "#90352a", "orange": "#e37722",
    "deep orange": "#dd5f16", "blue": "#346aa7", "black": "#292828",
    "grey": "#909294", "gray": "#909294", "brown": "#85533d",
    "cream": "#efdeb3", "pink": "#ed97ab", "purple": "#805999",
    "violet": "#835a9c", "gold": "#bf932e", "silver": "#c4c4c3",
}
SWATCHES = list(dict.fromkeys(PALETTE.values()))


def pigment(shade):
    name = " ".join(shade.casefold().split())
    if name in PALETTE:
        return PALETTE[name]
    families = set(re.findall(r"[a-z]+", name)) & PALETTE.keys()
    if len(families) == 1 and not re.search(r"[/,+&]|\band\b", name):
        return PALETTE[families.pop()]
    return ""


def swatch(shade):
    colour = pigment(shade)
    if not colour:
        return '<span class="unknown" role="img" aria-label="Shade unavailable"></span>'
    return f'<span class="swatch" aria-hidden="true" style="--shade:{colour};--offset:{-28 * SWATCHES.index(colour)}px"></span>'


def candidates(samples, country):
    """Choose a dated example from the latest eligible report, favouring a quoted aerosol."""
    eligible = [s for s in samples if s["country"] == country and s["lab_duplicate"] != "true"
                and s["brand_status"] == "named" and s["brand_raw"] and s["lead_ppm"]
                and s["above_limit" if s["limit_in_force_ppm"] else "above_90"] == "true"]
    return sorted(eligible, key=lambda s: (
        s["study_year"], s["paint_type"] == "spray" and "“" in s["label_raw"],
        Decimal(s["lead_ppm"])), reverse=True)


def time_label(s):
    return "Tested " + s["verified_test_year"] if s["verified_test_year"] else "Study " + s["study_year"]


def search_fields(samples):
    options = "".join(f'<option>{esc(c)}</option>' for c in countries(samples))
    examples = {}
    for country in countries(samples):
        rows = candidates(samples, country)
        if rows:
            examples[country] = rows[0]["sample_id"]
    # Include one representative entry per reported name and country for typeahead.
    # A selection filters by name, never excluding lower readings for that name.
    brands = {}
    for s in sorted(samples, key=lambda s: (s["sample_id"] in examples.values(), s["study_year"]), reverse=True):
        if s["brand_status"] == "named" and s["lab_duplicate"] != "true":
            key = (s["country"], s["brand_raw"])
            brands.setdefault(key, dict(country=s["country"], brand=s["brand_raw"],
                                         shade=s["colour"], date=time_label(s),
                                         example=s["sample_id"] in examples.values()))
    data = json.dumps(list(brands.values()), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return f"""<div class="lookup">
<label for="country">Country of purchase<select name="country" id="country">
<option value="">All countries</option>{options}</select></label>
<div class="query"><label for="brand">Brand or country</label>
<input type="search" name="brand" id="brand" placeholder="Enter a brand or country" autocomplete="off"
 role="combobox" aria-autocomplete="list" aria-controls="suggestions" aria-expanded="false">
<ul id="suggestions" role="listbox" aria-label="Search suggestions" hidden></ul></div>
<button class="primary" type="submit">Search</button></div>
<script type="application/json" id="names">{data}</script>"""


# Only the aerosol format is documented for the initial illustration. Do not
# assume that solvent-based or decorative paint came in a particular container.
AEROSOL = """<svg class="aerosol" viewBox="0 0 86 164" aria-hidden="true" fill="none"
 stroke="currentColor" stroke-linejoin="round" stroke-width="1.8">
 <path d="M30 26V12Q40 9 50 12V26M30 15Q40 13 50 15M25 32V26Q40 23 55 26V32"/>
 <circle cx="46" cy="20" r="1.6" fill="currentColor"/>
 <path d="M14 48Q16 38 25 32Q40 29 55 32Q64 38 66 48M16 45Q40 41 64 45"/>
 <path fill="var(--paper)" d="M13 49Q40 45 67 49V152Q40 158 13 152Z"/>
 <path fill="var(--shade)" stroke="none" d="M14 76Q40 74 66 76V125Q40 128 14 125Z"/>
 <path stroke-width="1" d="M14 76Q40 74 66 76M14 125Q40 128 66 125M18 53V146M62 53V146"/>
 <path d="M13 148Q40 154 67 148M13 53Q40 49 67 53M16 153V156Q40 161 64 156V153"/>
 <path d="M55 17L71 9M56 20L78 19M55 23L71 29" stroke-linecap="round" stroke-width="1.4"/>
 </svg>"""


def feature(s, first):
    code = esc(s["sample_id"].partition(":")[2])
    colour = pigment(s["colour"])
    claim = s["label_claim"]
    title = ("The label said “" + esc(claim) + "”" if claim and "“" + claim + "”" in s["label_raw"]
             else esc(s["brand_raw"]))
    reading = f'{Decimal(s["lead_ppm"]):,f}'
    kind = "spray paint" if s["paint_type"] == "spray" else s["paint_type"]
    place = "the Philippines" if s["country"] == "Philippines" else esc(s["country"])
    when = (f'tested in {place} in {s["verified_test_year"]}' if s["verified_test_year"]
            else f'in the {s["study_year"]} study in {place}')
    made = ""
    if s["manufacture_date"]:
        value = s["manufacture_date"]
        d = date.fromisoformat(value + {4: "-01-01", 7: "-01", 10: ""}[len(value)])
        made = "Made " + (f"{d.day} " if len(value) == 10 else "") + (f"{d:%b} " if len(value) >= 7 else "") + str(d.year)
    elif s["manufacture_raw"].casefold() not in ("", "n/a", "na", "-", "no"):
        made = "Manufacture as printed · " + esc(s["manufacture_raw"])
    threshold = s["limit_in_force_ppm"]
    comparison = f'{threshold} ppm limit' if threshold else "90 ppm benchmark"
    access = "Some PDF hosts require a browser check."
    if s["report_id"] == "philippines-2023":
        alt = s["source_url"].replace("-2_0.pdf", "-2.pdf")
        access = f'If the PDF is blocked, try the <a href="{esc(alt)}">alternate copy</a>.'
    paint = ""
    if colour:
        paint = f"""<div class="specimen" aria-hidden="true"><div class="paint"></div>
{AEROSOL if s['paint_type'] == 'spray' else ''}</div>"""
    product = "" if title == esc(s["brand_raw"]) else " " + esc(s["brand_raw"])
    shade = " " + esc(s["colour"].lower()) if s["colour"] else ""
    return f"""<article class="feature" data-id="{esc(s['sample_id'])}" style="--shade:{colour or 'transparent'}"{'' if first else ' hidden'}>
<div class="story-copy"><h2>{title}</h2>
<p>One{shade}{product} sample {when} contained <strong>{reading} ppm</strong> of lead, above the {comparison}.</p>
<div class="sources"><a href="{route(sample=s['sample_id'])}">View test {code}</a>
<a href="{esc(s['source_url'])}">Report PDF p. {esc(s['source_page'])}</a></div>
<p class="fine">ppm means parts per million. {access}</p></div>
<figure>{paint}<figcaption>{swatch(s['colour'])}<div>{code} · {esc(s['colour'])} · {esc(kind)}
<span class="sub">{made + ' · ' if made else ''}{'Illustrative shade' if colour else 'Shade unavailable'}</span></div></figcaption></figure>
</article>"""


def story(samples, country):
    eligible = candidates(samples, country)
    if not eligible:
        return f'<section data-story="{esc(country)}" hidden>Browse all available results for {esc(country)}.</section>'
    top = eligible[0]
    fields = ("report_id", "brand_raw", "brand_key", "paint_type")
    group = [s for s in eligible if all(s[k] == top[k] for k in fields) and s["colour"]][:3] or [top]
    selector = ""
    if len(group) > 1:
        choices = "".join(f"""<label><input type="radio" name="{esc(country)}" value="{i}"{'' if i else ' checked'}>
{swatch(s['colour'])}<span>{esc(s['colour'])}<small>{esc(s['sample_id'].partition(':')[2])}</small></span>
<b>{Decimal(s['lead_ppm']):,f} ppm</b></label>""" for i, s in enumerate(group))
        selector = f'<fieldset class="choices"><legend>Compare samples from this report</legend>{choices}</fieldset>'
    return f"""<section data-story="{esc(country)}"{'' if country == 'Philippines' else ' hidden'}>
<div class="eyebrow">After the headlines <span>{esc(country)} · {time_label(top)}</span></div>
<div aria-live="polite">{''.join(feature(s, i == 0) for i, s in enumerate(group))}</div>
{selector}</section>"""

def overview(samples, country):
    rows = [s for s in samples if s["country"] == country and s["lab_duplicate"] != "true"]
    year = max(s["study_year"] for s in rows)
    latest = [s for s in rows if s["study_year"] == year]
    n = len(latest)
    above = sum(s["above_90"] == "true" for s in latest)
    unresolved = sum(s["above_90"] == "unknown" for s in latest)
    if latest[0]["report_id"] == "indonesia-2021":
        body = (f"{above} of {n} solvent-based paint samples above the 90 ppm benchmark. "
                "A binding limit was unverified for this comparison.")
    elif latest[0]["report_id"] == "bangladesh-2025":
        body = f"Only {n} of 161 results were listed, all above 90 ppm. The other 93 are available only in aggregate."
    else:
        body = f"{above} of {n} samples measured above the 90 ppm benchmark."
        if unresolved:
            body += f" {unresolved} unresolved."
    return f"""<div data-overview="{esc(country)}" hidden>
<h2>{esc(country)} · {year}</h2><p>{body}</p>
<a href="{route(country=country)}">See all {len(rows)} samples in {esc(country)}</a> · <a href="{nav.TIMELINES.file}#{country.lower().replace(' ', '-')}">Study context</a></div>"""


def problem(samples):
    """Keep the opening comparison tied to the same rows as the label claims view."""
    report = "philippines-2023"
    rows = [s for s in label_vs_lab(samples) if s["report_id"] == report
            and s["paint_type"] == "spray" and s["label_claim"] in {"Lead Free", "No Pb"}]
    if not rows:
        return "<p>Choose where you bought the paint, then search for a brand or browse the tests.</p>"
    highest = max(rows, key=lambda row: Decimal(row["lead_ppm"]))
    if len({s["limit_in_force_ppm"] for s in rows}) != 1 or not highest["limit_in_force_ppm"]:
        raise ValueError("Check the common limit before displaying the opening comparison.")
    count = "five" if len(rows) == 5 else str(len(rows))
    noun = "samples" if len(rows) != 1 else "sample"
    year = esc(highest["study_year"])
    limit = esc(highest["limit_in_force_ppm"])
    reading = f'{Decimal(highest["lead_ppm"]):,f}'
    return f"""<p class="problem"><a class="health-source" href="https://www.who.int/news-room/fact-sheets/detail/lead-poisoning-and-health">Lead in paint</a> can harm a child’s developing brain.
<span id="study-example">In a {year} study in the Philippines, <a href="{nav.CLAIMS.href}?q={report}">{count} spray paint {noun}</a> labelled as lead&#8209;free exceeded the {limit}&nbsp;ppm limit. One measured <a class="finding" href="{route(sample=highest['sample_id'])}" title="{reading} parts per million of lead">{reading}&nbsp;ppm</a>.</span>
<span id="study-guide" hidden>Search for a brand or browse the tests in this country. Each result links to the study that reported it.</span></p>"""


def home(samples):
    names = countries(samples)
    total = sum(s["lab_duplicate"] != "true" for s in samples)
    reports = len({s["report_id"] for s in samples})
    atlas = Path(__file__).with_name("explore_atlas.html").read_text(encoding="utf8")
    if set(re.findall(r'data-country="([^"]+)"', atlas)) != set(names):
        raise ValueError("Map coverage has changed. Update the label positions and run scripts/draw_atlas.py.")
    links = "".join(f'<a href="{route(country=c)}">{esc(c)}</a>' for c in names)
    return f"""<div class="wrap">
<section class="hero" id="explore">
<div class="intro"><h1>Was your paint tested for lead?</h1>
{problem(samples)}
<form action="{nav.SEARCH.href}" role="search">{search_fields(samples)}</form>
<a id="browse" href="{nav.SEARCH.href}">Browse all tested paints</a></div>
<figure class="atlas">{atlas}
<figcaption id="overview" aria-live="polite">
<div data-overview="">Choose a shaded country. Unshaded countries have no records here.</div>
{''.join(overview(samples, c) for c in names)}</figcaption></figure>
</section>
<section class="stories" aria-label="After the headlines">{''.join(story(samples, c) for c in names)}</section>
<section id="countries"><h2>Explore by country</h2>
<p>{total:,} physical samples from {reports} reports. Each test describes a single sample. These studies cannot establish national rates or the safety of paint in your home.</p>
<div class="links">{links}</div></section>
<noscript>Use the country links or browse the {nav.DATABASE.link()}. Without JavaScript all rows are shown.
{nav.TIMELINES.link()} · {nav.CROSS_COUNTRY.link()}</noscript>
</div>"""
