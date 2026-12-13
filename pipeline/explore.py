"""Generate the consumer lookup and its evidence from the same laboratory rows."""
from datetime import date
from decimal import Decimal
from html import escape as esc
import json
from pathlib import Path
import re
from urllib.parse import urlencode

from pipeline import navigation as nav
from pipeline.analyze import label_comparisons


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


def feature(s, first, claims):
    code = esc(s["sample_id"].partition(":")[2])
    colour = pigment(s["colour"])
    claim = s["label_claim"]
    title = ("The label said “" + esc(claim) + "”" if claim and "“" + claim + "”" in s["label_raw"]
             else esc(s["brand_raw"]))
    if s["brand_status"] == "anonymized":
        title = "Anonymized as " + esc(s["brand_raw"])
    elif not title:
        title = "Brand undisclosed"
    label_link = ""
    if s["sample_id"] in claims:
        query = urlencode({"q": s["sample_id"]})
        label_link = f'<a href="{nav.CLAIMS.href}?{query}">Label Checks</a>'
    elif s["label_source_url"]:
        label_link = f'<a href="{esc(s["label_source_url"])}">Label evidence</a>'
    reading = f'{Decimal(s["lead_ppm"]):,f}'
    kind = "spray paint" if s["paint_type"] == "spray" else s["paint_type"]
    tested = f'In {s["verified_test_year"]}, the lab' if s["verified_test_year"] else "The lab"
    made = ""
    if s["manufacture_date"]:
        value = s["manufacture_date"]
        d = date.fromisoformat(value + {4: "-01-01", 7: "-01", 10: ""}[len(value)])
        made = "Made " + (f"{d.day} " if len(value) == 10 else "") + (f"{d:%b} " if len(value) >= 7 else "") + str(d.year)
    elif s["manufacture_raw"].casefold() not in ("", "n/a", "na", "-", "no"):
        made = "Date on can · " + esc(s["manufacture_raw"])
    threshold = s["limit_in_force_ppm"]
    comparison = (f"The legal limit was {threshold} ppm." if threshold else
                  "For comparison, we use 90 ppm.")
    access = "The PDF link takes you to the lab table."
    if s["report_id"] == "philippines-2023":
        alt = s["source_url"].replace("-2_0.pdf", "-2.pdf")
        access = f'If the report won’t open, try the <a href="{esc(alt)}">alternate copy</a>.'
    paint = ""
    if colour:
        paint = f"""<div class="specimen" aria-hidden="true"><div class="paint"></div>
{AEROSOL if s['paint_type'] == 'spray' else ''}</div>"""
    product = "" if s["brand_status"] != "named" or title == esc(s["brand_raw"]) else " " + esc(s["brand_raw"])
    shade = " " + esc(s["colour"].lower()) if s["colour"] else ""
    return f"""<article class="feature" data-id="{esc(s['sample_id'])}" style="--shade:{colour or 'transparent'}"{'' if first else ' hidden'}>
<div class="story-copy"><h3>{title}</h3>
<p>{tested} found <strong>{reading} ppm</strong> of lead in this{shade}{product} sample. {comparison}</p>
<div class="sources"><a href="{route(sample=s['sample_id'])}">View test {code}</a>
<a href="{esc(s['source_url'])}">Report PDF p. {esc(s['source_page'])}</a>{label_link}</div>
<p class="fine">Lead is measured in parts per million (ppm). {access}</p></div>
<figure>{paint}<figcaption>{swatch(s['colour'])}<div>{code} · {esc(s['colour'])} · {esc(kind)}
<span class="sub">{made + ' · ' if made else ''}{'Illustrative shade' if colour else 'Shade unavailable'}</span></div></figcaption></figure>
</article>"""


def story(samples, country, claims=()):
    eligible = candidates(samples, country)
    # An unnamed example can illustrate a report, but never a brand suggestion.
    if not eligible:
        eligible = sorted((s for s in samples if s["country"] == country and s["lead_ppm"]
                           and s["lab_duplicate"] != "true" and s["above_90"] == "true"
                           and (not s["limit_in_force_ppm"] or s["above_limit"] == "true")),
                          key=lambda s: Decimal(s["lead_ppm"]), reverse=True)[:1]
    if not eligible:
        return ""
    top = eligible[0]
    fields = ("report_id", "brand_raw", "brand_key", "paint_type")
    group = [s for s in eligible if all(s[k] == top[k] for k in fields) and s["colour"]][:3] or [top]
    selector = ""
    if len(group) > 1:
        choices = "".join(f"""<label><input type="radio" name="{esc(country)}-{esc(top['report_id'])}" value="{i}"{'' if i else ' checked'}>
{swatch(s['colour'])}<span>{esc(s['colour'])}<small>{esc(s['sample_id'].partition(':')[2])}</small></span>
<b>{Decimal(s['lead_ppm']):,f} ppm</b></label>""" for i, s in enumerate(group))
        selector = f'<fieldset class="choices"><legend>Compare samples from this report</legend>{choices}</fieldset>'
    report = top["report_id"]
    guide = ("Pick a colour to see how much lead the lab found in that sample." if selector else
             "Open the test to see where the paint was bought, or check the lab report.")
    return f"""<section data-story="{esc(country)}" data-report="{esc(report)}"{'' if report == OPENING else ' hidden'}>
<div class="story-heading"><h2>Inside one paint test</h2><span>{esc(country)} · {top["study_year"]} study</span></div>
<p class="guide">{guide}</p>
<div aria-live="polite">{''.join(feature(s, i == 0, claims) for i, s in enumerate(group))}</div>
{selector}</section>"""


OPENING = "philippines-2023"


# One named cohort per country. Nepal has two reports in 2021, so select explicitly.
FEATURED = (OPENING, "indonesia-2021", "bangladesh-2025", "india-2025",
            "nepal-2021", "kenya-2017", "sri-lanka-2021")


def study_counts(rows, reference):
    """Use the same denominator in the hero and the map, even for partial reports."""
    high = sum(s["above_90"] == "true" for s in rows)
    uncertain = sum(s["above_90"] == "unknown" for s in rows)
    n = len(rows)
    if rows[0]["report_id"] == "bangladesh-2025":
        n = int(reference["report_n"])
        if high != int(reference["report_above_90"]) or high != len(rows) or n < high:
            raise ValueError("Recheck Bangladesh's partial publication")
    return n, high, uncertain


def finding(rows, reference):
    report = rows[0]["report_id"]
    country = rows[0]["country"]
    n, high, uncertain = study_counts(rows, reference)
    rest = n - high - uncertain
    legal = all(s["limit_in_force_ppm"] == "90" for s in rows)
    if report == OPENING and (not legal or rest):
        raise ValueError("Review the opening study, legal scope and chart categories")
    outcome = "exceeded the lead limit" if legal else "had over 90 ppm of lead"
    percent = f"{round(100*high/n)}%"
    if uncertain and legal:
        percent = "At least " + percent
    lead = f"{percent} were over the limit of 90 parts per million (ppm)."
    if not legal:
        lead = f"That’s {percent} of the samples. We use 90 parts per million (ppm) for comparison."
        if report == "kenya-2017":
            lead = f"About {percent} were above 90 parts per million (ppm). The law came later."
        elif report == "sri-lanka-2021":
            lead = f"That’s {percent} above 90 parts per million (ppm). Limits varied by paint type."
    groups = [("high", high, "above 90 ppm"), ("low", rest, "at or below"),
              ("hatch", uncertain, "inconclusive")]
    marks = "".join(f'<i class="{kind}"></i>' * size for kind, size, _ in groups)
    key = "".join(f'<span><i class="{kind}"></i>{size} {label}</span>'
                  for kind, size, label in groups if size)
    prompt = "What was tested?"
    action = f"See the {n} tests"
    if uncertain:
        prompt = "Why inconclusive?"
        limits = sorted({int(Decimal(s["censor_limit_ppm"])) for s in rows if s["above_90"] == "unknown"})
        bounds = " or ".join(str(v) for v in limits)
        note = (f"The lab reported lead levels below {bounds} ppm without giving an exact number. "
                "A reading of 95 ppm would fit that description and still be above 90.")
        if report == "kenya-2017":
            note += (f" The report counts {reference['report_above_90']} above 90 ppm. "
                     f"We could confirm {high} from the table.")
    elif report == "bangladesh-2025":
        prompt = f"Why only {high} records?"
        action = f"See {high} listed tests"
        note = (f"The report gives individual results for the {high} paints above 90 ppm. "
                f"It includes the other {rest} in the totals only.")
    elif report == "indonesia-2021":
        note = (f"The study covered 120 paints. We counted the {n} solvent-based household paints here. "
                "We couldn’t confirm a legal limit for them at the time.")
    elif report == "sri-lanka-2021":
        note = ("The study included enamel, floor paints, lacquers and other finishes. "
                "The legal limit depended on the type of paint. We use 90 ppm here to compare them.")
    else:
        note = f"{paint_types(rows)}. These results cover only the paints the researchers bought."
        if report == "nepal-2021":
            note = "Researchers bought these household paints in July and August 2021. A separate study tested spray paints."
    return f"""<article class="finding" data-report="{report}" aria-label="{esc(country)} study">
<p class="eyebrow">{esc(country)} · {rows[0]["study_year"]}&nbsp;study</p>
<h2><span>{high} of {n}</span> paint samples {outcome}.</h2>
<p class="lead">{lead}</p>
<div class="marks" style="--count:{n}" aria-hidden="true">{marks}</div>
<div class="mark-key">{key}</div>
<div class="chart-links"><details><summary>{prompt}</summary><p>{esc(note)}</p></details>
<a href="{route(country=country, report=report)}">{action}</a></div></article>"""


def carousel_controls(kind, count):
    study = kind == "study"
    prefix = "study-" if study else ""
    noun = "study" if study else "story"
    return f"""<div class="carousel-controls {kind}-controls" hidden>
<button type="button" class="previous" id="prev-{noun}" aria-label="Previous {noun}">←</button>
<span class="position" id="{prefix}position">1 / {count}</span>
<button type="button" class="next" id="next-{noun}" aria-label="Next {noun}">→</button></div>"""


def study_carousel(physical, references):
    slides = []
    names = set()
    for report in FEATURED:
        cohort = [s for s in physical if s["report_id"] == report]
        if not cohort or len({s["country"] for s in cohort}) != 1:
            raise ValueError(f"Expected a single country for {report}")
        names.add(cohort[0]["country"])
        slides.append(finding(cohort, references[report]))
    if len(slides) != len(names) or sorted(names) != countries(physical):
        raise ValueError("Feature exactly one study for each country")
    return f"""<div id="studies" data-carousel role="region" aria-roledescription="carousel" aria-label="Featured paint studies">
<h1 class="sr-only">Lead paint studies by country</h1>
<div class="study-slides" data-track>{''.join(slides)}</div>
{carousel_controls("study", len(slides))}</div>"""


def paint_types(rows):
    kinds = sorted({" ".join(s["paint_type"].split()).lower() for s in rows})
    if len(kinds) == 1:
        return {"solvent-based home use": "Solvent-based household paints",
                "spray": "Spray paints"}.get(kinds[0], kinds[0].capitalize())
    if len(kinds) > 4:
        return "Mixed paints including " + ", ".join(kinds[:3])
    return ", ".join(kinds).capitalize()


def study_summary(rows, reference, first):
    country = rows[0]["country"]
    report = rows[0]["report_id"]
    n, above, unknown = study_counts(rows, reference)
    # A short detail from each report helps explain the count or the dates beside it.
    note = {
        "bangladesh-2015": "Researchers bought these paints before the 90 ppm limit took effect in September 2018.",
        "bangladesh-2021": "The 90 ppm rule covered 49 household paints. The other 14 were industrial or anti-corrosion paints.",
        "global-2009": "The original study covered several countries. These are the samples bought in Sri Lanka, before its 2013 rules.",
        "india-2007": "The study included 31 solvent-based household paints and 38 water-based paints. Researchers bought them in 2006.",
        "india-cse-2009": "Researchers bought paint in two rounds, in 2007–08 and again in May 2009. We couldn’t confirm the lab dates.",
        "india-2013": "This is the study behind the 90% headline. Researchers bought these paints between November 2012 and May 2013.",
        "india-2015": "Only five samples were at or below 90 ppm. India’s limit took effect two years after this report.",
        "india-2017": "Researchers bought these paints before India’s 90 ppm rule took effect in November 2017.",
        "india-2018": "We could confirm that the law applied to 20 samples. For the other 12, the purchase dates were unclear.",
        "india-2020": "For ten samples, we couldn’t tell if the extra time allowed for selling older stock applied.",
        "india-2025": "The lab tested these paints in 2023. The report came out in 2025. It includes five spray paints.",
        "kenya-2017": "The report counts 35 above 90 ppm. We could confirm 34. One result says only “below 200 ppm”. Kenya’s limit came later.",
        "nepal-2010": "Researchers bought these paints in the Kathmandu Valley. Nepal’s 90 ppm rule came into force in 2015.",
        "nepal-2021": "These are household paints. Choose the 2021 spray paint study to see the separate set of 21 cans.",
        "nepal-spray-2021": "These are spray paints. Choose the other 2021 study to see the 62 household paints.",
        "philippines-2023": "Of the 14 spray paints, 12 were above the limit. The study also tested decorative, industrial and anti-corrosion paints.",
        "sri-lanka-2015": "The legal limit for these paints was 600 ppm. Of the 56 samples, 26 exceeded it and one was inconclusive at 600 ppm.",
        "sri-lanka-2021": "The five samples above 90 ppm were three anti-corrosion paints and two lacquers. The legal limit depended on the type of paint.",
    }.get(report, "")
    action = "View study results"
    if report == "bangladesh-2025":
        note = f"You can look up the {above} samples above 90 ppm. The report gives only a combined count for the other {n-above}."
        action = f"View {above} published sample records"
    elif report == "indonesia-2021":
        note = ("Table 10 lists 101 household paints out of 120 paints tested. "
                "We couldn’t confirm a legal limit for these samples at the time.")
    elif report == "philippines-2022-spray":
        note = ("Researchers screened 100 paints. We have individual lab results only for the 85 above 90 ppm. "
                "That’s why this group shows 100%.")
    elif report == "south-asia-2011":
        note = f"The researchers bought paint in three countries. We’ve counted just the samples from {country} here."
    elif report == "india-2019":
        note = "The lab tested three samples twice. You’ll see both readings, but we counted each sample once."
    pct = round(above * 100 / n)
    result = f'{above} of {n} above 90 ppm'
    uncertainty = f" · {unknown} inconclusive" if unknown else ""
    return f"""<div class="cohort" data-report="{esc(report)}"{'' if first else ' hidden'}>
<h3>{esc(country)} · {rows[0]["study_year"]} study</h3>
<p>{esc(paint_types(rows))}</p>
<div class="meter" aria-hidden="true"><i class="high" style="width:{100*above/n:.4f}%"></i><i class="hatch" style="width:{100*unknown/n:.4f}%"></i></div>
<p class="ratio"><strong>{pct}%</strong> {result}{uncertainty}</p>
<p class="sub">{esc(note or 'We use 90 ppm to compare studies. The legal limit depends on when and where the paint was bought and what kind it was.')}</p>
<a href="{route(country=country, report=report)}">{action}</a></div>"""


def country_panel(country, groups, references):
    switch = ""
    if len(groups) > 1:
        options = ""
        for report, rows in groups:
            kind = paint_types(rows)
            if "," in kind:
                kind = "Mixed paints"
            elif "household" in kind.lower() or "home use" in kind.lower():
                kind = "Household"
            elif len(kind) > 17:
                kind = kind.split()[0]
            size = references[report]["report_n"] if report == "bangladesh-2025" else len(rows)
            options += f'<option value="{esc(report)}">{rows[0]["study_year"]} · {esc(kind)} ({size})</option>'
        switch = f'<label>Choose a study<select class="study-select">{options}</select></label>'
    summaries = "".join(study_summary(rows, references[r], i == 0) for i, (r, rows) in enumerate(groups))
    return f"""<div data-overview="{esc(country)}" hidden>{switch}
<div aria-live="polite">{summaries}</div>
<a class="all-country" href="{route(country=country)}">All tests in {esc(country)}</a></div>"""


def news(physical, references):
    items = json.loads(Path(__file__).with_name("headlines.json").read_text(encoding="utf8"))
    slides = []
    for i, item in enumerate(items):
        report = item["report_id"]
        rows = [s for s in physical if s["report_id"] == report and s["country"] == item["country"]]
        if not rows:
            raise ValueError("News source has no corresponding report")
        total, high, _ = study_counts(rows, references[report])
        row = {key: esc(value) for key, value in item.items()}
        slides.append(f"""<article class="slide" data-report="{row['report_id']}" aria-label="{i+1} of {len(items)}">
<div class="clipping"><p>{row['country']} · {row['type']}</p>
<h3>{row['title']}</h3>
<p>{row['publisher']} · {row['date']}</p>
<a href="{row['url']}">Read original</a></div>
<div class="follow"><p class="eyebrow">Our count from the study</p>
<p class="news-result"><strong>{high} of {total}</strong> above 90 ppm</p>
<p>{row['summary']}</p><a href="{row['ledger']}">{row['question']}</a></div></article>""")
    return f"""<section id="headlines" data-carousel aria-roledescription="carousel" aria-labelledby="news-title">
<h2 id="news-title">After the headlines</h2>
<p class="guide">When a paint tested above the legal limit, did anyone check it again? We searched {len(references)} reports and flagged the brands where we couldn’t find a later test. Pick a story to see what we found.</p>
<div class="slides" data-track>{''.join(slides)}</div>
{carousel_controls("news", len(items))}
<p class="retest-link">{nav.RETEST.link()}</p></section>"""


def home(samples, validation):
    references = {r["report_id"]: r for r in validation}
    names = countries(samples)
    physical = [s for s in samples if s["lab_duplicate"] != "true"]
    reports = len({s["report_id"] for s in physical})
    atlas = Path(__file__).with_name("explore_atlas.html").read_text(encoding="utf8")
    if set(re.findall(r'data-country="([^"]+)"', atlas)) != set(names):
        raise ValueError("Map coverage has changed. Update the label positions and run scripts/draw_atlas.py.")
    panels, features = [], []
    claims = {s["sample_id"] for s in label_comparisons(samples)}
    for country in names:
        grouped = {}
        for s in physical:
            if s["country"] == country:
                grouped.setdefault(s["report_id"], []).append(s)
        groups = sorted(grouped.items(), key=lambda x: (-int(x[1][0]["study_year"]), x[0]))
        panels.append(country_panel(country, groups, references))
        features.extend(story(rows, country, claims) for _, rows in groups)
    return f"""<div class="wrap">
<noscript><style>.choices{{display:none}}</style></noscript>
<section class="hero" id="explore">
{study_carousel(physical, references)}
<div class="intro"><h2>Find a paint by brand or country</h2>
<p class="guide">Type a brand or pick the country where you bought the paint.</p>
<form action="{nav.SEARCH.href}" role="search">{search_fields(samples)}</form>
<a id="browse" href="{nav.SEARCH.href}">Browse all tested paints</a></div>
</section>
<div class="stories">{''.join(features)}</div>
<section id="countries"><h2>What did tests find in each country?</h2>
<p class="guide">Pick a shaded country to see the results. If there’s more than one study, you can switch between them.</p>
<div class="atlas">{atlas}
<div id="overview"><div data-overview=""><p>Where we have test results</p>
<p class="sub">Shading shows where researchers bought paint. It doesn’t tell you how much lead they found.</p></div>
{''.join(panels)}</div></div>
<noscript>Open the {nav.DATABASE.link()} to look up a country, or {nav.TIMELINES.link()} to compare studies.</noscript>
</section>
{news(physical, references)}
<p class="coverage-note">{len(physical):,} physical samples across {reports} reports in {len(names)} countries. We counted each can once. These tests can’t tell us how common lead is nationwide or whether the paint in your home is safe.</p>
</div>"""
