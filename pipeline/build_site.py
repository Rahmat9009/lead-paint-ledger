"""Build the GitHub Pages site from audited local data."""

from datetime import date
from decimal import Decimal
from hashlib import sha256
from html import escape
import json
import re
from collections import defaultdict
from pathlib import Path
from shutil import copyfile

from pipeline.common import DATA, ROOT, read_csv
from pipeline.analyze import label_vs_lab
from pipeline.normalize import exceeds

DOCS = ROOT / "docs"
WHO = "https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint"
UNEP = "https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint"
DEMO_URL = "https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf"
NOTICE = "This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing."


def esc(value):
    return escape(str(value))


def link(text, url):
    return f'<a href="{esc(url)}">{esc(text)}</a>'


def date_label(value):
    if len(value) == 4:
        return value
    if len(value) == 7:
        day = date.fromisoformat(value + "-01")
        return f"{day:%B %Y}"
    day = date.fromisoformat(value)
    return f"{day.day} {day:%B %Y}"


def ppm(value):
    return f"{Decimal(value):,f} ppm" if value != "" else "Unreported"


def percent(count, n):
    return f"{100 * count / n:.0f}%"


def document(title, main, *, prefix="", script=""):
    script = f'{script}\n<script defer src="{prefix}ledger.js"></script>' 
    nav = "".join(link(label, prefix + href) for label, href in (
        ("Timelines", "index.html#timelines"), ("Cross-country", "index.html#cross-country"),
        ("Search", "search.html"), ("Label vs Lab", "label-vs-lab.html"),
        ("Re-test radar", "retest-radar.html"), ("Validation", "index.html#validation"),
        ("Methods", "index.html#methods"),
    ))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Dated lead paint sample results traced to the original NGO lab reports.">
<title>{esc(title)}</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{prefix}style.css">
{script}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="wordmark" href="{prefix}index.html"><span class="mark" aria-hidden="true"></span>Lead Paint Ledger</a>
<nav aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{main}
</main>
<footer class="footer"><div class="wrap">{link("Download samples · CSV", prefix + "samples.csv")}{link("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>
</body>
</html>
"""


def brand_path(key):
    name = re.sub(r"[^a-z0-9]+", "-", key.partition(" | ")[0].lower()).strip("-")[:42] or "brand"
    return f"brands/{name}-{sha256(key.encode()).hexdigest()[:12]}.html"


def sample_table(samples, outcome_heading="Lead at purchase", *, search=False, brand_links=True):
    body = []
    for s in samples:
        place = ", ".join(filter(None, (s["city"], s["country"])))
        if s["lead_ppm"]:
            measured = ppm(s["lead_ppm"])
        elif s["censored"] == "true":
            if s["censor_limit_ppm"]:
                bound_str = f'<{s["censor_limit_ppm"]} ppm'
                if s["lead_ppm_raw"].startswith(("<", "≤")):
                    measured = bound_str
                else:
                    measured = f'{s["lead_ppm_raw"] or "ND"} ({bound_str})'
                ref_limit = s["limit_in_force_ppm"] or s.get("report_stated_limit_ppm") or "90"
                ref_rel = (
                    s["above_limit"] if s["limit_in_force_ppm"]
                    else exceeds(s["lead_ppm"], s["censor_limit_ppm"], int(ref_limit))
                )
                if ref_rel == "censored_below":
                    measured += f" (below {ref_limit})"
            else:
                measured = f'{s["lead_ppm_raw"]} (ND, bound unreported)' if s["lead_ppm_raw"] else "ND (bound unreported)"
        else:
            measured = s["lead_ppm_raw"] or "Unreported"
        status = s["law_status"].capitalize()
        if s["law_status"] == "before":
            status = "No binding limit in force at purchase"
        if s["limit_in_force_ppm"]:
            status = {
                "true": "Measured above ",
                "false": "Measured at or below ",
                "censored_below": "Censored below ",
                "unknown": "Unresolved relative to ",
            }[s["above_limit"]]
            status += ppm(s["limit_in_force_ppm"])
        elif s.get("report_stated_limit_ppm"):
            rel = exceeds(s["lead_ppm"], s["censor_limit_ppm"], int(s["report_stated_limit_ppm"]))
            prefix = {
                "true": "Measured above ",
                "false": "Measured at or below ",
                "censored_below": "Censored below ",
                "unknown": "Unresolved relative to ",
            }[rel]
            status = f'{prefix}{ppm(s["report_stated_limit_ppm"])} · {s["law_status"]}'
        label = s["brand_raw"] or "Brand undisclosed"
        label = link(label, brand_path(s["brand_key"])) if brand_links and s["brand_key"] else esc(label)
        data = ""
        if search:
            data = " " + " ".join(f'data-{key}="{esc(s[field])}"' for key, field in (
                ("brand", "brand_raw"), ("manufacturer", "manufacturer_raw"), ("country", "country"),
                ("year", "study_year"), ("duplicate", "lab_duplicate"),
            ))
        dup_note = ""
        if s.get("lab_duplicate") == "true":
            ref = s.get("duplicate_of", "").partition(":")[2]
            dup_note = f'<span class="sub">lab duplicate{f" of {esc(ref)}" if ref else ""}</span>'
        date_note_html = ""
        if s.get("date_note"):
            raw_mfg = f' (mfg: {esc(s["manufacture_raw"])})' if s.get("manufacture_raw") else ""
            date_note_html = f'<span class="sub">{esc(s["date_note"])}{raw_mfg}</span>'
        type_note = ""
        if s.get("paint_type_raw") and s["paint_type_raw"].casefold() != s["paint_type"].casefold():
            type_note = f'<span class="sub">{esc(s["paint_type_raw"])}</span>'
        body.append(f"""<tr{data}>
<td><strong>{label}</strong>
<span class="sub">{esc(s["manufacturer_raw"])}</span>
{f'<span class="sub">{esc(s["match_status"])}</span>' if s["match_status"].startswith("possible match") else ""}</td>
<td>One sample · {esc(s["colour"] or "colour unreported")}<span class="sub">{esc(s["paint_type"])}</span>{type_note}{dup_note}</td>
<td>{esc(place)}<span class="sub">{esc(s["purchase_period"])} · {esc(s["study_year"])} study</span>{date_note_html}</td>
<td>{esc(s["ngo"])}<span class="sub">Lab: {esc(s["lab"] or "unreported")}</span></td>
<td class="numeric">{esc(measured)}<span class="sub">{esc(status)}</span></td>
<td>{link(s["label_claim"], s["label_source_url"]) if s["label_claim"] else "—"}</td>
<td>{link("PDF p. " + s["source_page"], s["source_url"])}</td></tr>""")
    return table(("Brand / manufacturer", "Paint sample", "Purchase / study", "Study team / lab", outcome_heading, "Label claim", "Source"), body)


def table(headers, rows):
    cols = "".join(f'<th scope="col">{esc(header)}</th>' for header in headers)
    return f'<div class="scroll-table" tabindex="0" role="region" aria-label="{esc(headers[0])} table"><table><thead><tr>{cols}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def study_row(study, limit):
    n = study["n"]
    count = study["benchmark_above"]
    measured_below = study["benchmark_measured_below"]
    censored_below = study["benchmark_censored_below"]
    unknown = study["benchmark_unknown"]
    legal_n = study["legal_n"]
    note = {
        "before": "Before the law · no binding limit in force at purchase",
        "after": "After the law",
        "partly dated": "Some purchase dates unresolved",
        "undated": "Purchase dates unresolved",
    }[study["period"]]
    dates = study["reported_purchase"]
    if legal_n:
        legal = (
            f'<p class="sub">Binding comparison ({legal_n} samples): <b>{study["legal_above"]}</b> measured above {limit} ppm'
            f' · {study["legal_measured_below"]} measured at or below'
            f' · {study["legal_censored_below"]} censored below'
            f' · {study["legal_unknown"]} unresolved'
        )
        if legal_n != n:
            legal += f' · limit applicability unresolved for {n - legal_n} samples'
        legal += "</p>"
    else:
        legal = ""
    details = ""
    if study["brands"]:
        summary = f'View named brands · {len(study["brands"])} named brand records with samples above {limit} ppm'
        rows = [sample for brand in study["brands"] for sample in brand["samples"]]
        details = f'<details><summary>{summary}</summary>{sample_table(rows)}</details>'
    if study["unnamed_above"]:
        details += f'<p class="sub">The report leaves brands undisclosed for {study["unnamed_above"]} sample results above the limit.</p>'
    unresolved_bar = f'<span class="unresolved" style="width: {100 * unknown / n:.2f}%"></span>' if unknown else ""
    # Highlight only studies fully under a binding 90 ppm limit (matches the legend in home()).
    binding = int(bool(legal_n) and legal_n == n and str(limit) == "90")
    return f"""<li class="study" data-binding="{binding}">
<div class="study-top"><div><p class="study-date">{link(study["year"] + " study", study["url"])}</p>
<p class="sub">{esc(dates)}</p></div><span class="phase">{esc(note)}</span>
<p class="study-total"><strong>{count}/{n}</strong> <span>{percent(count, n)} measured above</span></p></div>
<div class="track" aria-hidden="true"><span style="width: {100 * count / n:.2f}%"></span><span class="below" style="width:{100 * measured_below / n}%"></span><span class="bound" style="width:{100 * censored_below / n}%"></span>{unresolved_bar}</div>
<p class="sub">At {limit} ppm: {count} measured above · {measured_below} measured at or below · {censored_below} censored below · {unknown} unresolved</p>
{legal}{details}</li>"""


def country_card(entry):
    law, country = entry["law"], entry["country"]
    limit = law["limit_ppm"]
    law_url = f'{law["source_url"]}#page={law["source_page"].split("-")[0]}'
    note = f'<p class="sub">{esc(entry["note"])}</p>' if entry.get("note") else ""
    cards = "".join(study_row(study, limit) for study in entry["studies"])
    return f"""<article class="country" id="{country.lower().replace(" ", "-")}">
<h3>{esc(country)} <small>{limit} ppm</small></h3>
<details class="context"><summary>Legal &amp; regulatory context</summary>
<p class="law"><span>{limit} ppm</span> {link("Effective " + date_label(law["effective_date"]), law_url)}</p>
{note}</details>
<ol class="studies">{cards}</ol></article>"""


def validation_table(rows, sources):
    body = []
    for r in rows:
        source = sources[r["report_id"]]
        page = r["report_pages"].split("-")[0].split(" ")[0]
        report_link = link(source["title"], source["url"] + "#page=" + page)
        reported_above = r["report_above_90"] or "unreported"
        if r["report_percent_above_90"]:
            reported_above += " · " + r["report_percent_above_90"] + "%"
        ipen = ""
        if r["ipen_n"]:
            ipen = (
                f'{r["ipen_n"]} samples · {r["ipen_percent_above_90"]}% >90'
                f' · {r["ipen_percent_above_600"]}% >600 · {r["ipen_percent_above_10000"]}% >10,000'
                f' · {ppm(r["ipen_max_ppm"])} max (p. {r["ipen_page"]})'
            )
        body.append(f"""<tr>
<td>{report_link}<span class="sub">{esc(source["year"])} · {esc(r["scope"])}</span></td>
<td class="metrics"><b>{esc(r["extracted_n"])} samples</b><br>{esc(r["extracted_above_90"])} above 90 ppm
<dl><dt>&gt;90 ppm</dt><dd>{esc(r["extracted_percent_above_90"])}%</dd><dt>&gt;600 ppm</dt><dd>{esc(r["extracted_percent_above_600"])}%</dd><dt>&gt;10,000 ppm</dt><dd>{esc(r["extracted_percent_above_10000"])}%</dd><dt>Max</dt><dd>{ppm(r["extracted_max_ppm"])}</dd></dl>
<details><summary>Measurement counts</summary>{esc(r["extracted_n"])} samples · {esc(r["extracted_above_90"])} measured above 90 ppm
<span class="sub">{esc(r["extracted_percent_above_90"])}% >90 · {esc(r["extracted_percent_above_600"])}% >600 · {esc(r["extracted_percent_above_10000"])}% >10,000 · {ppm(r["extracted_max_ppm"])} max</span>
<span class="sub">At 90 ppm: {esc(r["extracted_above_90"])} measured above · {esc(r["extracted_measured_below_90"])} measured at or below · {esc(r["extracted_censored_below_90"])} censored below · {esc(r["extracted_unknown_at_90"])} unresolved</span></details></td>
<td>{esc(r["report_n"])} samples · {esc(reported_above)} above 90 ppm<span class="sub">{ppm(r["report_max_ppm"])} max</span></td>
<td><span class="status">{esc(r["report_check"])}</span></td><td><span class="status">{esc(r["ipen_check"])}</span><span class="sub">{esc(ipen)}</span></td></tr>""")
    return table(("Report", "Ledger extraction", "Report summary", "Report check", "IPEN database"), body)


def cross_country_section(matches):
    groups = []
    for match in matches:
        dates = ", ".join(sorted({row["study_year"] for row in match["samples"]}))
        title = f'{match["name"]} · {match["kind"].lower()} · {", ".join(match["countries"])}'
        groups.append(f"""<details class="match"><summary>{esc(title)}</summary>
<p class="sub">{esc(match["paint_type"])} · {esc(dates)} studies · {esc(match["match_status"])}</p>
{sample_table(match["samples"])}</details>""")
    return f"""<section class="wrap section" id="cross-country" aria-labelledby="cross-title">
<div class="section-heading"><h2 id="cross-title">Across countries</h2>
<p>Brands and manufacturers with samples above 90 ppm in at least two countries, grouped by paint type. This is a shared numerical benchmark. A repeated name alone cannot establish a shared manufacturer. Purchase-time limits appear with each sample.</p></div>
{"".join(groups) or "<p>No matches in the published dataset.</p>"}
</section>"""


def home(timelines, validation, sources, matches, samples):
    cards = "".join(country_card(entry) for entry in timelines)
    audit = validation_table(validation, sources)
    squares = '<span class="square high"></span>' * 20 + '<span class="square unresolved"></span>' * 26
    physical = sum(s.get("lab_duplicate") != "true" for s in samples)
    reports = len({s["report_id"] for s in samples})
    countries = len({s["country"] for s in samples})
    kicker = f"{physical:,} PHYSICAL SAMPLES / {reports} REPORTS / {countries} COUNTRIES"
    atlas = (Path(__file__).with_name("explore_atlas.html")).read_text(encoding="utf-8").rstrip("\n")
    return f"""<section class="hero">
<div class="wrap hero-inner"><div class="intro">
<h1><span class="kicker">{kicker}</span>What happened after the <em>lead paint laws?</em></h1>
<p class="deck">Even after the Philippines phased in its ban, a spray paint labelled “Lead Free” measured 78,000 ppm against a 90 ppm limit.</p>
<p>The Lead Paint Alliance sought laws in every country by 2020. At year-end, 79 countries (41%) had confirmed binding controls. {link("UNEP 2020 update", UNEP)}</p>
<p>Binding controls were confirmed by 48% of countries (WHO, as of 16 January 2024). {link("WHO indicator", WHO)}</p>
<a class="primary" href="#explore">Explore by country <span aria-hidden="true">↓</span></a>
</div><figure class="spotlight">
<figcaption><span class="kicker">PHILIPPINES · MAY–JUL 2023</span>
<strong>20 of 46</strong> <span>confirmed above 90 ppm; 26 unresolved (reported as &lt;100 or &lt;200)</span></figcaption>
<div class="squares" aria-hidden="true">{squares}</div>
<p class="spot-note">One yellow Sinag Paint Aerosol spray sample (manufactured May 2022, bought 2023, tested by SGS Forensic Laboratories) carried a “Lead Free” label yet measured <b>78,000 ppm</b>.</p>
{link("Check sample PH-36 · PDF p. 30", DEMO_URL + "#page=30")}
</figure></div>
</section>
<section class="wrap section" id="explore">
<div class="section-heading"><h2>Explore by country</h2><p>Select a country for legal dates, study results and individual samples. Kenya has no eligible post-law study in this ledger.</p></div>
{atlas}
<dialog aria-labelledby="place"><button autofocus>Close ×</button><div id="ledger"></div></dialog><div id="tip" hidden></div>
</section>
<section class="wrap section" id="timelines" aria-labelledby="timeline-title">
<div class="section-heading"><h2 id="timeline-title">Law vs reality</h2>
<p>Share of solvent-based household paint samples above each country’s eventual limit. Each study shows its own sample count. These shares are not national averages. Legal comparisons apply only where the limit was in force for the sample.</p></div>
<div class="legend"><span>Measured above benchmark</span><span class="binding-key">Above binding 90 ppm limit</span><span>At or below</span><span>Censored below</span><span>Unresolved</span></div><div class="country-grid">{cards}</div></section>
{cross_country_section(matches)}
<section class="wrap section" id="validation" aria-labelledby="validation-title">
<div class="section-heading"><h2 id="validation-title">Validation</h2>
<p>Compare extracted sample counts, shares strictly above 90 ppm, 600 ppm, and 10,000 ppm, and maximums with the published reports and IPEN’s October 2024 country-studies database (which lists one latest study per country).</p></div>
{audit}
<p class="sub">{link("See the source pages and discrepancies", "https://github.com/Rahmat9009/lead-paint-ledger/blob/main/VERIFY.md")}</p>
</section>
<section class="wrap section" id="methods" aria-labelledby="methods-title">
<div class="section-heading"><h2 id="methods-title">Methods &amp; limits</h2></div>
<div class="method-grid">
<div><h3>Sampling</h3><p>NGOs bought paints by convenience, often selecting specific brands and bright colours. The shares describe the samples in each study. Companies may have reformulated since purchase.</p></div>
<div><h3>Measurements</h3><p>Results below a detection or reporting limit stay censored with their raw text and bound. A censored value counts as censored-below a limit only if its bound is at or below that limit (e.g. &lt;60 ppm vs 90 ppm); otherwise it is unresolved at that threshold. Counts show measured-above, measured-at-or-below, censored-below, and unresolved separately. Exact equality is counted at the threshold. The 37 Sri Lanka 2021 rows were AI-transcribed from Annex 3 images and independently re-checked against the images with a second AI model (37/37 values matched).</p></div>
<div><h3>Dates and identities</h3><p>We apply scope, effective dates and stock transitions to the purchase period. Matching uses normalized brand names, plus manufacturers where reported. Conflicting or undisclosed identities remain separate.</p></div>
</div>
<p class="notice">{NOTICE}</p>
</section>"""


def main():
    timelines = json.loads((DATA / "timelines.json").read_text(encoding="utf-8"))
    validation = read_csv(DATA / "validation.csv")
    sources = {row["report_id"]: row for row in read_csv(DATA / "source_manifest.csv")}
    matches = json.loads((DATA / "cross_country.json").read_text(encoding="utf-8"))
    samples = read_csv(DATA / "samples.csv")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(document("Lead Paint Ledger", home(timelines, validation, sources, matches, samples)), encoding="utf-8")
    build_laws_json()
    build_search(samples)
    build_label_vs_lab(samples)
    build_retest_radar(json.loads((DATA / "retest_radar.json").read_text(encoding="utf-8")), sources)


def build_laws_json():
    """Publish data/laws.csv grouped by country for the country explorer (docs/ledger.js)."""
    laws = defaultdict(list)
    for row in read_csv(DATA / "laws.csv"):
        laws[row["country"]].append({**row, "date": date_label(row["effective_date"])})
    laws = dict(sorted(laws.items()))
    (DOCS / "laws.json").write_text(json.dumps(laws, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def options(values, first):
    return f'<option value="">{esc(first)}</option>' + "".join(
        f'<option value="{esc(value)}">{esc(value)}</option>' for value in values
    )


def build_search(samples):
    groups = defaultdict(list)
    by_label = defaultdict(list)
    for sample in samples:
        if sample["brand_key"]:
            groups[sample["brand_key"]].append(sample)
    for key in sorted(groups):
        by_label[key.partition(" | ")[0]].append(key)
    expected = set()
    for key, rows in groups.items():
        display = rows[0]["brand_raw"]
        count = sum(s.get("lab_duplicate") != "true" for s in rows)
        dup_count = len(rows) - count
        dup_text = f" (plus {dup_count} lab duplicate{'s' if dup_count != 1 else ''})" if dup_count else ""
        countries_str = ", ".join(sorted({s["country"] for s in rows}))
        years_str = ", ".join(sorted({s["study_year"] for s in rows}))
        maker_str = rows[0]["manufacturer_raw"] or "Manufacturer not reported"
        scope_line = (
            f"{countries_str} · {years_str} · {maker_str}"
            if " | unverified | " in key
            else f"{maker_str} · {countries_str} · {years_str}"
        )
        label = key.partition(" | ")[0]
        siblings = [other for other in by_label[label] if other != key]
        sibling_note = ""
        if siblings:
            sib_links = []
            for other in siblings:
                orows = groups[other]
                ocountry = ", ".join(sorted({s["country"] for s in orows}))
                oyears = ", ".join(sorted({s["study_year"] for s in orows}))
                omaker = orows[0]["manufacturer_raw"] or "manufacturer not reported"
                sib_links.append(link(f"{orows[0]['brand_raw']} ({ocountry}, {oyears}, {omaker})", "../" + brand_path(other)))
            sibling_note = (
                '<p class="notice"><strong>Possible match — not confirmed:</strong> '
                "Other records with the same brand name are kept on separate country/report pages because manufacturer identity is not confirmed across studies: "
                + " · ".join(sib_links) + ".</p>"
            )
        content = f"""<section class="wrap section">
<p>{link("← Search all samples", "../search.html")}</p>
<div class="section-heading"><h1 class="page-title">{esc(display)}</h1>
<p class="sub">{esc(scope_line)}</p>
<p>{count} dated sample{"s" if count != 1 else ""}{dup_text}. The table includes measured-above, measured-at-or-below, censored-below, and unresolved results relative to documented limits, where applicable.</p></div>
{sibling_note}
<p class="notice">{NOTICE}</p>
{sample_table(rows, brand_links=False)}
<p class="sub">Companies may have reformulated since these samples were bought.</p>
</section>"""
        target = DOCS / brand_path(key)
        target.parent.mkdir(exist_ok=True)
        expected.add(target)
        target.write_text(document(f"{display} | Lead Paint Ledger", content, prefix="../"), encoding="utf-8")
    for obsolete in (DOCS / "brands").glob("*.html"):
        if obsolete not in expected and re.fullmatch(r"[a-z0-9-]+-[a-f0-9]{12}\.html", obsolete.name):
            obsolete.unlink()
    countries = options(sorted({s["country"] for s in samples}), "All countries")
    years = options(sorted({s["study_year"] for s in samples}, reverse=True), "All study years")
    physical_total = sum(s.get("lab_duplicate") != "true" for s in samples)
    dup_total = len(samples) - physical_total
    count_label = f"{physical_total} samples" + (f" (+ {dup_total} lab duplicates)" if dup_total else "")
    content = f"""<section class="wrap section">
<div class="section-heading"><h1 class="page-title">Search paint samples</h1>
<p>Browse dated samples from the original NGO lab reports.</p></div>
<p class="notice">{NOTICE}</p>
<form id="filters" class="filters" role="search">
<label>Brand<input id="brand" name="brand" type="search"></label>
<label>Manufacturer<input id="manufacturer" name="manufacturer" type="search"></label>
<label>Country<select id="country" name="country">{countries}</select></label>
<label>Study year<select id="year" name="year">{years}</select></label>
<button type="reset">Clear filters</button>
</form>
<div class="results-bar"><p id="result-count" aria-live="polite">{count_label}</p>
<div><a href="samples.csv" download>Download CSV</a> <a href="samples.json" download>Download JSON</a></div></div>
{sample_table(samples, search=True)}
<div class="pager" id="pager" hidden><button type="button" id="previous">Previous</button><button type="button" id="next">Next</button></div>
<noscript><p>Enable JavaScript to filter the table. All rows and downloads are available above.</p></noscript>
</section>"""
    (DOCS / "search.html").write_text(document("Search samples | Lead Paint Ledger", content,
        script='<script src="search.js" defer></script>'), encoding="utf-8")
    copyfile(DATA / "samples.csv", DOCS / "samples.csv")
    (DOCS / "samples.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_label_vs_lab(samples):
    matches = label_vs_lab(samples)
    quoted_n = sum(s["claim_basis"] == "quoted can wording" for s in matches)
    coded_n = len(matches) - quoted_n
    rows = []
    for s in matches:
        name = link(s["brand_raw"], brand_path(s["brand_key"])) if s["brand_key"] else "Brand undisclosed"
        basis = s["claim_basis"]
        if basis == "quoted can wording":
            claim = link("“" + s["label_claim"] + "”", s["label_source_url"])
        else:
            claim = link(s["label_claim"], s["label_source_url"])
        place = ", ".join(filter(None, (s["city"], s["country"])))
        sentence = f'This label claimed {claim} ({esc(basis)}); one sample tested at {ppm(s["lead_ppm"])} in {s["test_year"]}.'
        rows.append(f"""<tr><td>{name}<span class="sub">{esc(s["manufacturer_raw"])}</span></td>
<td>{sentence}<span class="sub">{esc(s["colour"])} · {esc(s["paint_type"])} · {esc(place)} · {esc(s["purchase_period"])}</span>
<span class="sub">{esc(s["ngo"])} · Lab: {esc(s["lab"])}</span></td>
<td>{ppm(s["limit_in_force_ppm"])}</td><td>{link("PDF p. " + s["source_page"], s["source_url"])}</td></tr>""")
    content = f"""<section class="wrap section">
<div class="section-heading"><h1 class="page-title">Label vs Lab</h1>
<p>{len(matches)} samples with reported lead-related claims and a measurement above the applicable limit — an index of published observations distinguishing quoted can wording ({quoted_n} samples) from report-coded answers ({coded_n} samples).</p></div>
{table(("Brand / manufacturer", "Sample and label evidence", "Limit at purchase", "Lab source"), rows)}
<p class="notice">{NOTICE}</p>
</section>"""
    (DOCS / "label-vs-lab.html").write_text(document("Label vs Lab | Lead Paint Ledger", content), encoding="utf-8")


def radar_table(rows, sources):
    result = []
    for r in rows:
        name = link(r["brand"], brand_path(r["brand_key"]))
        where = esc(r["country"])
        identity = esc(r["manufacturer"].split(",", 1)[0]) if r["manufacturer"] else "Manufacturer undisclosed"
        date = r["last_test_year"]
        latest = f"Latest report in this ledger for this recorded name ({date})"
        outcome = {
            "yes": f'{r["last_above_count"]} sample(s) measured above the binding limit',
            "no": "All applicable samples at or below / censored below the binding limit",
            "no binding limit at purchase": "No binding limit in force at purchase",
            "unknown": "Binding comparison unresolved",
        }[r["last_above_limit"]]
        evidence = " · ".join(link(f'{sources[report]["year"]} report p. {page}', url)
                              for report, page, url in r["test_sources"])
        later = {"yes": "Yes", "no": "No later rule found", "unknown": "Unverified"}[r["law_after_test"]]
        if r["later_laws"]:
            later = "<br>".join(link(
                f'{law["limit_ppm"]} ppm · {law["effective_date"]} · {law["scope"]}',
                law["source_url"] + "#page=" + law["source_page"].split("-")[0],
            ) for law in r["later_laws"])
        if r["above_later_limit"]:
            later += '<span class="sub">At least one sample was above this later benchmark</span>'
        variants_html = ""
        if r.get("related_variants"):
            vlinks = " · ".join(
                link(f'{v["brand"]} ({v["last_test_year"]})', brand_path(v["brand_key"]))
                for v in r["related_variants"]
            )
            variants_html = f'<span class="sub">Related recorded names to review together: {vlinks}</span>'
        result.append(f"""<tr><td><strong>{name}</strong><span class="sub">{where} · {identity}</span>{variants_html}</td>
<td><strong>{date}</strong><span class="sub">{latest}</span></td>
<td>{outcome}<span class="sub">{r["last_test_rows"]} sample(s) in that report year</span></td>
<td>{later}</td><td>{evidence}</td></tr>""")
    return table(("Country / recorded name", "Latest ledger report", "Latest ledger result", "Law after that report", "Latest report sources"), result)


def variant_review_section(rows, sources):
    by_country = defaultdict(list)
    for row in rows:
        if row.get("related_variants"):
            by_country[row["country"]].append(row)
    clusters = []
    for country, group in sorted(by_country.items()):
        by_key = {r["brand_key"]: r for r in group}
        seen = set()
        for r in group:
            k = r["brand_key"]
            if k in seen:
                continue
            comp = []
            stack = [k]
            while stack:
                cur = stack.pop()
                if cur in seen or cur not in by_key:
                    continue
                seen.add(cur)
                comp.append(by_key[cur])
                for v in by_key[cur].get("related_variants", []):
                    if v["brand_key"] not in seen:
                        stack.append(v["brand_key"])
            if len(comp) >= 2:
                comp.sort(key=lambda x: (x["brand"].casefold(), x["last_test_year"], x["brand_key"]))
                names = " / ".join(dict.fromkeys(x["brand"] for x in comp))
                clusters.append((country, names, comp))
    clusters.sort(key=lambda item: (item[0], item[1].casefold()))
    blocks = []
    for country, names, comp in clusters:
        blocks.append(
            f'<details class="match"><summary>{esc(country)} · {esc(names)} ({len(comp)} recorded entries)</summary>'
            f'<p class="sub">Related recorded names kept separate for review; identity is not assumed unless both brand name and manufacturer match.</p>'
            f'{radar_table(comp, sources)}</details>'
        )
    if not blocks:
        return ""
    return (
        f'<div class="section-heading radar-heading"><h2>Related recorded name variants ({len(clusters)} groups for review)</h2>'
        f'<p>Recorded names in the same country that share a core brand stem (for example Sinag Paint Aerosol / Sinag Spray Paint / Sinag) are grouped here for review without merging unconfirmed identities.</p></div>'
        + "".join(blocks)
    )


def build_retest_radar(rows, sources):
    ranked = sorted(
        (row for row in rows if row["follow_up_candidate"]),
        key=lambda r: (r["last_test_year"], r["country"], r["brand"].casefold(), r["brand_key"]),
    )
    pre_law = sorted(
        (row for row in rows if row["above_90_before_law"] and not row["follow_up_candidate"]),
        key=lambda r: (r["last_test_year"], r["country"], r["brand"].casefold(), r["brand_key"]),
    )
    by_country = defaultdict(list)
    for row in rows:
        by_country[row["country"]].append(row)
    countries = "".join(f'<details class="match"><summary>{esc(country)} · {len(group)} recorded names</summary>'
                        f'{radar_table(group, sources)}</details>' for country, group in sorted(by_country.items()))
    ranking = radar_table(ranked, sources) if ranked else "<p>No entries meet this criterion in the reports collected in this ledger.</p>"
    older = radar_table(pre_law, sources) if pre_law else "<p>No entries in the reports collected in this ledger.</p>"
    variants_block = variant_review_section(rows, sources)
    content = f"""<section class="wrap section">
<div class="section-heading"><h1 class="page-title">Re-test radar</h1>
<p>Follow-up queue limited to the reports collected in this ledger. Each row reflects the latest report in this ledger for this recorded name (using the study year when a separate test year is unpublished), not an exhaustive check of all public testing worldwide.</p></div>
<p class="notice">{NOTICE}</p>
<h2>Follow-up queue: binding-limit exceedances ({len(ranked)} recorded names)</h2>
<p>Recorded names whose latest report in this ledger had a sample measured above the binding limit in force at purchase, ordered oldest ledger report first.</p>
{ranking}
<details class="match"><summary>{len(pre_law)} recorded names above 90 ppm before a law took effect, with no later report in this ledger</summary>
<p class="sub">These recorded names had at least one sample above 90 ppm before a binding limit took effect for that paint type and have no later report in this ledger for this recorded name.</p>
{older}</details>
{variants_block}
<div class="section-heading radar-heading"><h2>All country and recorded-name entries ({len(rows)})</h2>
<p>When multiple reports in this ledger give samples for the same latest report year, the results include those records together.</p></div>
{countries}
</section>"""
    (DOCS / "retest-radar.html").write_text(document("Re-test radar | Lead Paint Ledger", content), encoding="utf-8")


if __name__ == "__main__":
    main()
