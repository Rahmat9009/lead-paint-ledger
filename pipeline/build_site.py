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
from functools import lru_cache
from pipeline.analyze import label_comparisons
from pipeline.histories import by_sample
from pipeline.normalize import exceeds
from pipeline import explore, navigation as nav

DOCS = ROOT / "docs"
WHO = "https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint"
UNEP = "https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint"
MARK = Path(__file__).with_name("mark.svg").read_text(encoding="utf8")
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


def document(title, main, *, prefix="", script="", parent=None):
    def links(destinations):
        return "".join(page.link(prefix) for page in destinations)

    short = {nav.SEARCH: "Search", nav.CLAIMS: "Labels"}
    primary = "".join(
        f'<a href="{prefix}{page.href}" aria-label="{page.label}"><span>{page.label}</span>'
        f'<span class="compact">{short[page]}</span></a>' if page in short else page.link(prefix)
        for page in nav.PRIMARY
    )
    section = f' data-parent="{esc(prefix + parent.file)}"' if parent else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Dated lead paint sample results traced to the original NGO lab reports.">
<title>{esc(title)}</title>
<link rel="icon" href="{prefix}favicon.svg">
<link rel="stylesheet" href="{prefix}style.css">
<script defer src="{prefix}ledger.js"></script>
{script}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast wrap"{section}>
<div class="mast-inner">
<a class="wordmark" href="{prefix}{nav.EXPLORE.href}" aria-label="Lead Paint Ledger home">{MARK}<span>Lead Paint Ledger</span></a>
<nav aria-label="Primary">{primary}
<details class="more"><summary aria-label="More pages" title="More pages">
<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" fill="currentColor">
<circle cx="4" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="20" cy="12" r="2"/></svg>
</summary><div class="more-links">{links(nav.MORE)}</div></details></nav>
</div>
</header>
<main id="main">
{main}
</main>
<footer class="footer"><div class="wrap links">
{links(nav.FOOTER)}
{link("Download CSV", prefix + "samples.csv")}{link("Download JSON", prefix + "samples.json")}
{link("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>
</body>
</html>
"""


def brand_path(key):
    name = re.sub(r"[^a-z0-9]+", "-", key.partition(" | ")[0].lower()).strip("-")[:42] or "brand"
    return f"brands/{name}-{sha256(key.encode()).hexdigest()[:12]}.html"


def display_brand(s):
    if s["brand_status"] == "anonymized":
        return f'Anonymized in source report ({s["brand_raw"]})'
    return s["brand_raw"] or "Brand undisclosed"


def dated(s):
    if s["verified_test_year"]:
        return f'Tested {s["verified_test_year"]} · Report {s["study_year"]}'
    if s["report_id"] == "india-cse-2009":
        return f'Collection cohort {s["test_year"]} · Study {s["study_year"]} · Test year unconfirmed'
    return f'Study {s["study_year"]} · Test year unconfirmed'


def law_link(s):
    if not s["law_source_url"]:
        return ""
    return link(s["law_name"] + " · effective " + s["law_effective_date"], s["law_source_url"])


def history_line(r):
    prior = r["prior_year"] + " · " + r["prior_ppm"] + " ppm"
    current = r["year"] + " · " + r["ppm"] + " ppm"
    older = link(prior, r["prior_url"]) if r["prior_url"] else esc(prior)
    caveat = " Unresolved at 90 ppm." if r["above_90"] == "unknown" else ""
    return (f'{older} → {link(current, r["latest_url"])} · '
            f'{link("Table 2, p. " + r["table_page"], r["table_url"])}'
            f'<span class="sub">{esc(r["note"] + caveat)}</span>')


@lru_cache(maxsize=1)
def histories():
    return by_sample()


def extra_evidence(s, *, expanded=False):
    parts = []
    if s["law_source_url"]:
        parts.append(law_link(s))
    if s["manufacture_raw"].lower() not in {"", "no", "n/a", "-", "na"}:
        parts.append("Manufacture date · " + esc(s["manufacture_raw"]))
    if s["batch_raw"]:
        parts.append("Batch · " + esc(s["batch_raw"]))
        if s["batch_note"]:
            parts.append(esc(s["batch_note"]))
    if s["report_id"] == "bangladesh-2025":
        parts.append("The ledger assigns a row number because the report gives no sample IDs. "
                     "Purchase date and coverage of these categories are unconfirmed.")
    if s["report_id"] == "philippines-2023":
        parts.append(link("Alternate report · PDF p. " + s["source_page"],
                          s["source_url"].replace("-2_0.pdf", "-2.pdf")))
    if s["report_id"] == "sri-lanka-2021":
        parts.append(link("Publisher’s copy", "https://ejustice.lk/lead-content-of-paints-in-sri-lanka-october-2021/"))
    if s["report_id"] == "indonesia-2021":
        parts.append(link("Voluntary standard during study · p. 6", s["source_url"].split("#")[0] + "#page=6"))
        parts.append(link("Nexus3 English copy · open PDF p. " + s["source_page"],
                          "https://drive.google.com/file/d/1P6QMvAjyEvecM9H8cQSWl6Ks-CJ7vVzG/view"))
    previous = histories().get(s["sample_id"], [])
    if previous:
        parts.extend(history_line(row) for row in previous)
    if not parts:
        return ""
    if expanded:
        return ("<h3>Product history &amp; evidence</h3>" if previous else "<h3>Supporting evidence</h3>") + "".join(f"<p>{v}</p>" for v in parts)
    title = "Product history &amp; evidence" if previous else "More evidence"
    return f'<details><summary>{title}</summary>' + "".join(f"<p>{v}</p>" for v in parts) + "</details>"


def comparison(s):
    if s["lead_ppm"]:
        measured = ppm(s["lead_ppm"])
    elif s["censored"] == "true":
        if s["censor_limit_ppm"]:
            bound_str = f'<{s["censor_limit_ppm"]} ppm'
            if s["lead_ppm_raw"].startswith(("<", "≤")):
                measured = s["lead_ppm_raw"] + " ppm"
            else:
                measured = f'{s["lead_ppm_raw"] or "ND"} ({bound_str})'
            ref_limit = s["limit_in_force_ppm"] or s.get("report_stated_limit_ppm") or "90"
            ref_rel = (
                s["above_limit"] if s["limit_in_force_ppm"]
                else exceeds(s["lead_ppm"], s["censor_limit_ppm"], int(ref_limit))
            )
            if ref_rel == "censored_below" and s["limit_in_force_ppm"]:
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
    if not s["limit_in_force_ppm"]:
        relation = {"true": "Above", "false": "At or below", "censored_below": "Below",
                    "unknown": "Unresolved at"}[s["above_90"]]
        if s["law_status"] == "unverified":
            status = "Binding limit unverified"
        status += f" · {relation} 90 ppm benchmark"
    return measured, status


def attributes(s):
    return " " + " ".join(f'data-{key}="{esc(s[field])}"' for key, field in (
        ("brand", "brand_raw"), ("manufacturer", "manufacturer_raw"), ("country", "country"),
        ("year", "study_year"), ("report", "report_id"), ("duplicate", "lab_duplicate"), ("kind", "paint_type"),
        ("colour", "colour"), ("id", "sample_id"), ("named", "brand_status"),
        ("date", "test_year"), ("basis", "year_basis"),
    ))


def sample_table(samples, outcome_heading="Result and comparison", *, search=False, brand_links=True):
    body = []
    for s in samples:
        place = ", ".join(filter(None, (s["city"], s["country"])))
        measured, status = comparison(s)
        label = display_brand(s)
        label = link(label, brand_path(s["brand_key"])) if brand_links and s["brand_key"] else esc(label)
        data = attributes(s) if search else ""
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
        claim = link(s["label_claim"] or s["label_raw"], s["label_source_url"]) if s["label_source_url"] else esc(s["label_status"])
        if s["claim_verdict"]:
            claim += f'<span class="sub">{esc(s["claim_verdict"])}</span>'
        if s["coverage"]:
            type_note += f'<span class="sub">{esc(s["coverage"])}</span>'
        body.append(f"""<tr{data}>
<td><strong>{label}</strong>
<span class="sub">{esc(s["manufacturer_raw"])}</span>
{f'<span class="sub">{esc(s["match_note"])}</span>' if s["match_note"] else ""}</td>
<td>{esc(s["sample_id"])} · {esc(s["colour"] or "colour unreported")}<span class="sub">{esc(s["paint_type"])}</span>{type_note}{dup_note}</td>
<td>{esc(place)}<span class="sub">{dated(s)}<br>{esc("Purchase · " + s["purchase_period"] if s["purchase_start"] or s["purchase_end"] else s["purchase_period"])}</span>{date_note_html}</td>
<td>{esc(s["ngo"])}<span class="sub">Lab: {esc(s["lab"] or "unreported")}</span></td>
<td class="numeric">{esc(measured)}<span class="sub">{esc(status)}</span></td>
<td>{claim}</td>
<td>{link("PDF p. " + s["source_page"], s["source_url"])}{extra_evidence(s)}</td></tr>""")
    return table(("Brand / manufacturer", "Paint sample", "Purchase / study", "Study team / lab", outcome_heading, "Label claim", "Source"), body)


def table(headers, rows, *, stacked=False):
    cols = "".join(f'<th scope="col">{esc(header)}</th>' for header in headers)
    if stacked:
        # Repeat column headings as inline labels when rows stack on small screens.
        def stack(row):
            labels = iter(headers)
            return re.sub(r"<td\b", lambda _: f'<td data-label="{esc(next(labels))}"', row)
        rows = [stack(row) for row in rows]
    classes = "scroll-table stacked" if stacked else "scroll-table"
    return f'<div class="{classes}" tabindex="0" role="region" aria-label="{esc(headers[0])} table"><table><thead><tr>{cols}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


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
    # Highlight only studies fully under a binding 90 ppm limit.
    binding = int(bool(legal_n) and legal_n == n and str(limit) == "90")
    return f"""<li class="study" data-binding="{binding}">
<div class="study-top"><div><p class="study-date">{link(study["year"] + " study", study["url"])}</p>
<p class="sub">{esc(dates)}</p></div><span class="phase">{esc(note)}</span>
<p class="study-total"><strong>{count}/{n}</strong> <span>{percent(count, n)} measured above</span></p></div>
<div class="track" aria-hidden="true"><span style="width: {100 * count / n:.2f}%"></span><span class="below" style="width:{100 * measured_below / n}%"></span><span class="bound" style="width:{100 * censored_below / n}%"></span>{unresolved_bar}</div>
<p class="sub">At {limit} ppm: {count} measured above · {measured_below} measured at or below · {censored_below} censored below · {unknown} unresolved</p>
{legal}{details}</li>"""


def study_context(country, samples, laws):
    """Keep aggregate comparisons separate from the dated household timelines."""
    rows = [s for s in samples if s["country"] == country and s["lab_duplicate"] != "true"
            and s["report_id"] != "bangladesh-2025"]
    rules = [law for law in laws if law["country"] == country]
    links = [link(f'{law["scope"]} · {law["limit_ppm"]} ppm from {date_label(law["effective_date"])}',
                  law["source_url"] + "#page=" + law["source_page"].split("-")[0]) for law in rules]
    standard = next((law for law in rules if law["scope"] == "solvent-based home use"), None)
    if not standard:
        return '<p>No binding limit verified for this study. The 90 ppm comparison is a benchmark only.</p>'
    before = [s for s in rows if s["law_status"] == "before"]
    after = [s for s in rows if s["limit_in_force_ppm"]]

    def breakdown(group, prior=False):
        if not group:
            return "No eligible samples"
        outcomes = [exceeds(s["lead_ppm"], s["censor_limit_ppm"], int(standard["limit_ppm"]))
                    if prior else s["above_limit"] for s in group]
        return (f'{len(group)} samples · {outcomes.count("true")} above · {outcomes.count("false")} at or below'
                f' · {outcomes.count("censored_below")} censored below · {outcomes.count("unknown")} unresolved')

    return f"""<details class="context"><summary>Purchase-time comparisons and rules by paint type</summary>
<p>Before the law, compared with the later {standard["limit_ppm"]} ppm household benchmark<br>{breakdown(before, True)}</p>
<p>After the law, compared with applicable binding limits across paint types<br>{breakdown(after)}</p>
<p class="sub">These groups exclude duplicates, unverified comparisons and the partial Bangladesh 2025 list.
They include unnamed samples. Unresolved readings stay in the denominator.</p>
<p>{"<br>".join(links)}</p></details>"""


def comparison_countries(timelines, samples):
    laws = read_csv(DATA / "laws.csv")
    by_country = {entry["country"]: entry for entry in timelines}
    blocks = []
    for country in explore.countries(samples):
        context = study_context(country, samples, laws)
        browse = link("Browse all tests in " + country, explore.route(country=country))
        if country in by_country:
            blocks.append(country_card(by_country[country], context, browse))
        else:
            note = ("The 2021 study lists 101 solvent-based samples in Table 10. "
                    "78 measured above 90 ppm. The wider study covers 120 samples across types."
                    if country == "Indonesia" else "No eligible post-law study in the ledger.")
            blocks.append(f'<section class="country" id="{esc(country.lower())}"><h3>{esc(country)}</h3>'
                          f'<p>{note}</p>{context}<p>{browse}</p></section>')
    return "".join(blocks)


def country_card(entry, context, browse):
    law, country = entry["law"], entry["country"]
    limit = law["limit_ppm"]
    law_url = f'{law["source_url"]}#page={law["source_page"].split("-")[0]}'
    note = f'<p class="sub">{esc(entry["note"])}</p>' if entry.get("note") else ""
    cards = "".join(study_row(study, limit) for study in entry["studies"])
    return f"""<article class="country" id="{country.lower().replace(" ", "-")}">
<h3>{esc(country)} <small>{limit} ppm</small></h3>
<details class="context"><summary>Legal &amp; regulatory context</summary>
<p class="law"><span>{limit} ppm</span> {link(law["law_name"] + " · Effective " + date_label(law["effective_date"]), law_url)}</p>
{note}</details>
{context}<p>{browse}</p>
<ol class="studies">{cards}</ol></article>"""


# Interpret the documented differences in VERIFY.md without changing the validation export.
def check_result(row, *, ipen=False):
    status = row["ipen_check" if ipen else "report_check"]
    summaries = {
        "global-2009": "15 of 33 gives 45.45%, about 0.05 percentage points above the printed 45.4%. Still unresolved.",
        "south-asia-2011": "One fewer sample (3.74 percentage points lower). Page 32 includes a reading of exactly 90 ppm. We count only readings above 90 ppm.",
        "india-2020": "29 of 32 gives 90.625%, 0.625 percentage points above the 90% on page 12. Still unresolved.",
        "kenya-2017": "One fewer confirmed sample (2.33 percentage points lower). One result below 200 ppm cannot resolve 90 ppm. Still unresolved.",
    }
    database = {
        "india-2020": "Above 10,000 ppm, 19 of 32 gives 59.38%, 13.38 percentage points above IPEN. Still unresolved. IPEN rounds the maximum down by 62 ppm.",
        "kenya-2017": "The confirmed share above 90 ppm is 2.33 percentage points lower than IPEN’s. Still unresolved.",
    }
    note = (database if ipen else summaries).get(row["report_id"])
    result = f'<span class="status">{esc(status)}</span>'
    if note and not status.startswith(("matches", "not ")):
        result += f'<span class="sub">{esc(note)}</span>'
    return result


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
        if r["report_id"] == "bangladesh-2025":
            body.append(f"""<tr id="check-{r["report_id"]}"><td>{report_link}<span class="sub">Bangladesh 2025 · {esc(r["scope"])}</span></td>
<td>{r["extracted_n"]} listed · {r["extracted_above_90"]} above 90 ppm
<span class="sub">{ppm(r["extracted_max_ppm"])} max · Excluded from pooled rates and brand rankings.</span></td>
<td>{r["report_above_90"]} of {r["report_n"]} above 90 ppm ({r["report_percent_above_90"]}%) · {ppm(r["report_max_ppm"])} max</td>
<td>{check_result(r)}</td><td>{check_result(r, ipen=True)}</td></tr>""")
            continue
        body.append(f"""<tr id="check-{r["report_id"]}">
<td>{report_link}<span class="sub">{esc(source["year"])} · {esc(r["scope"])}</span></td>
<td class="metrics"><b>{esc(r["extracted_n"])} samples</b><br>{esc(r["extracted_above_90"])} above 90 ppm
<dl><dt>&gt;90 ppm</dt><dd>{esc(r["extracted_percent_above_90"])}%</dd><dt>&gt;600 ppm</dt><dd>{esc(r["extracted_percent_above_600"])}%</dd><dt>&gt;10,000 ppm</dt><dd>{esc(r["extracted_percent_above_10000"])}%</dd><dt>Max</dt><dd>{ppm(r["extracted_max_ppm"])}</dd></dl>
<details><summary>Measurement counts</summary>{esc(r["extracted_n"])} samples · {esc(r["extracted_above_90"])} measured above 90 ppm
<span class="sub">{esc(r["extracted_percent_above_90"])}% >90 · {esc(r["extracted_percent_above_600"])}% >600 · {esc(r["extracted_percent_above_10000"])}% >10,000 · {ppm(r["extracted_max_ppm"])} max</span>
<span class="sub">At 90 ppm: {esc(r["extracted_above_90"])} measured above · {esc(r["extracted_measured_below_90"])} measured at or below · {esc(r["extracted_censored_below_90"])} censored below · {esc(r["extracted_unknown_at_90"])} unresolved</span></details></td>
<td>{esc(r["report_n"])} samples · {esc(reported_above)} above 90 ppm<span class="sub">{ppm(r["report_max_ppm"])} max</span></td>
<td>{check_result(r)}</td><td>{check_result(r, ipen=True)}<span class="sub">{esc(ipen)}</span></td></tr>""")
    return table(("Report", "Ledger extraction", "Report summary", "Report check", "IPEN database"), body, stacked=True)


def cross_country_section(matches):
    groups = []
    for match in matches:
        dates = ", ".join(sorted({row["study_year"] for row in match["samples"]}))
        title = f'{match["name"]} · {match["kind"].lower()} · {", ".join(match["countries"])}'
        groups.append(f"""<details class="match"><summary>{esc(title)}</summary>
<p class="sub">{esc(match["paint_type"])} · {esc(dates)} studies · {esc(match["match_status"])}</p>
{sample_table(match["samples"])}</details>""")
    return f"""<section class="wrap section" id="cross-country" aria-labelledby="cross-title">
<div class="section-heading"><h2 id="cross-title">{nav.CROSS_COUNTRY.label}</h2>
<p>Brands and manufacturers with samples above 90 ppm in at least two countries, grouped by paint type. This is a shared numerical benchmark. A repeated name alone cannot establish a shared manufacturer. Purchase-time limits appear with each sample.</p></div>
{"".join(groups) or "<p>No matches in the published dataset.</p>"}
</section>"""


def write_page(page, content, script="", parent=None):
    title = nav.CLAIMS_TITLE if page == nav.CLAIMS else page.label
    title = "Lead Paint Ledger" if page == nav.EXPLORE else f"{title} | Lead Paint Ledger"
    markup = document(title, content, script=script, parent=parent)
    (DOCS / page.file).write_text(markup, encoding="utf8")


def research_pages(timelines, validation, sources, matches, samples):
    cards = comparison_countries(timelines, samples)
    comparisons = f"""<section class="wrap section" id="timelines" aria-labelledby="timeline-title">
<div class="section-heading"><h1 class="page-title" id="timeline-title">{nav.TIMELINES.label}</h1>
<p class="cross-link">{nav.CROSS_COUNTRY.link()} groups brands or manufacturers with samples above 90 ppm in two or more countries. Check the evidence for each match.</p>
<p>Share of solvent-based household paint samples above each country’s eventual limit. Each study shows its own sample count. These shares are not national averages. Legal comparisons apply only where the limit was in force for the sample.</p></div>
<p>{link("Bangladesh 2025", nav.SEARCH.href + "?country=Bangladesh&year=2025")} lists only the 68 above 90 ppm of 161 tested. Those results are excluded from pooled rates and rankings. {link("Indonesia 2021", nav.SEARCH.href + "?country=Indonesia")} has 78 of 101 solvent-based samples above the 90 ppm benchmark. A binding limit was unverified for that comparison. Separately, the full study reported 88 of 120 across categories.</p>
<div class="legend"><span>Measured above benchmark</span><span class="binding-key">Above binding 90 ppm limit</span><span>At or below</span><span>Censored below</span><span>Unresolved</span></div><div class="country-grid">{cards}</div></section>
{cross_country_section(matches)}"""
    write_page(nav.TIMELINES, comparisons)
    audit = validation_table(validation, sources)
    checks = f"""
<section class="wrap section" id="validation" aria-labelledby="validation-title">
<div class="section-heading"><h1 class="page-title" id="validation-title">{nav.VALIDATION.label}</h1>
<p>We compared our counts with the published reports. See where they match and where they differ.</p>
<p>{nav.METHODOLOGY.link()} explains the checks. Browse individual tests in the {nav.DATABASE.link()}.</p>
<p class="sub">We compare counts, shares strictly above each threshold and maximum readings where available. The final column checks IPEN’s October 2024 database separately. It lists one latest study per country.</p></div>
{audit}
<p>{link("Validation CSV", "validation.csv")} · {link("Validation JSON", "validation.json")} · {nav.SCREENING.link()}</p>
<p class="sub">{link("See the source pages and discrepancies", "https://github.com/Rahmat9009/lead-paint-ledger/blob/main/VERIFY.md")}</p>
</section>
"""
    write_page(nav.VALIDATION, checks)
    methods = f"""<section class="wrap section" id="methods" aria-labelledby="methods-title">
<div class="section-heading"><h1 class="page-title" id="methods-title">{nav.METHODOLOGY.label}</h1></div>
<h2>How we checked the data</h2>
<div class="method-grid">
<div><h3>Reading the tables</h3>
<p>We used text tables for 21 reports. Two more required reading images. Codex helped extract data and check individual rows. The extra checks differed between the two image reports.</p>
<p><strong>Sri Lanka 2021.</strong> A second AI model rechecked the readings against the Annex 3 images on pages 17–18. All 37 readings matched.</p>
<p><strong>Indonesia 2021.</strong> The same AI assistant made a second pass over all 101 household entries. It checked the differently ordered roster in Annex 1 against fresh crops of Table 10. Neither process provides independent human review or independent AI verification of the full collection.</p></div>
<div><h3>Recounting the samples</h3>
<p>We retain duplicate lab rows but count each physical sample once. We compare counts above each threshold and the maximum reading with published figures where available. A result below 200 ppm can still exceed 90 ppm, so it remains inconclusive at 90.</p>
<p>In South Asia’s 2011 report, {link("page 32", sources["south-asia-2011"]["url"] + "#page=32")} includes a reading of exactly 90 ppm among 17 above the threshold. Counting only results above 90 gives 16 of 27. {link("See the worked example in Validation", nav.VALIDATION.href + "#check-south-asia-2011")}.</p></div>
<div><h3>Opening the evidence</h3>
<p>Open the PDF page link beside a test in the {nav.DATABASE.link()}. The archive check covered 24 of 26 PDFs. Two original files were unavailable for checksum checks. An indexed copy of the Philippine 2023 table matched all 46 rows. A different publisher copy of Sri Lanka 2021 matched all 37 readings but had a different checksum. See the {link("verification notes and alternative sources", "https://github.com/Rahmat9009/lead-paint-ledger/blob/main/VERIFY.md")}.</p></div>
<div><h3>From report to result</h3><p>We transcribe or extract each laboratory row with its page, retain the original reading, flag laboratory duplicates, and compare the totals against the published tables. We then check dates, scope and label wording. See {nav.VALIDATION.link()} for checks or download the data from {nav.DATABASE.link()}.</p>
<p>ppm means parts per million of lead. Illustrative colours follow the reported shade names. Outlined blanks mean the colour is uncertain. Paint colour cannot establish safety. Some report hosts may require a browser check. The database gives page numbers for manual lookup.</p></div>
<div><h3>Coverage</h3><p>Bangladesh’s 2025 report lists only 68 of 161 samples. The Philippines screening follow-up lists only the 85 confirmed above 90 ppm from 100 screened. Indonesia’s Table 10 gives 101 solvent-based results among 120 paints. See {nav.TIMELINES.link()} for the separate denominators. Counts of physical samples exclude laboratory duplicates and all {nav.SCREENING.link()} records.</p></div>
<div><h3>Why dates matter</h3><p>At the end of 2020, 79 countries (41%) had confirmed binding controls according to {link("UNEP", UNEP)}. {link("WHO", WHO)} reported 48% as of 16 January 2024. The studies here span changes in national rules. Check purchase dates and laws in {nav.TIMELINES.link()}.</p></div>
<div><h3>Sampling</h3><p>NGOs bought paints by convenience, often selecting specific brands and bright colours. The shares describe the samples in each study. Companies may have reformulated since purchase.</p></div>
<div><h3>Measurements</h3><p>Results below a detection or reporting limit stay censored with their raw text and bound. A censored value counts as censored-below a limit only if its bound is at or below that limit (e.g. &lt;60 ppm vs 90 ppm). Otherwise it is unresolved at that threshold. Counts show measured-above, measured-at-or-below, censored-below, and unresolved separately. Exact equality is counted at the threshold.</p></div>
<div><h3>Dates and identities</h3><p>We apply scope, effective dates and stock transitions to the purchase period. Matching uses normalized brand names, plus manufacturers where reported. Conflicting or undisclosed identities remain separate.</p></div>
</div>
<p class="notice">{NOTICE}</p>
</section>"""
    write_page(nav.METHODOLOGY, methods)


def main():
    histories.cache_clear()
    timelines = json.loads((DATA / "timelines.json").read_text(encoding="utf-8"))
    validation = read_csv(DATA / "validation.csv")
    sources = {row["report_id"]: row for row in read_csv(DATA / "source_manifest.csv")}
    matches = json.loads((DATA / "cross_country.json").read_text(encoding="utf-8"))
    samples = read_csv(DATA / "samples.csv")
    DOCS.mkdir(exist_ok=True)
    write_page(nav.EXPLORE, explore.home(samples, validation), '<script defer src="paint.js"></script><script defer src="headlines.js"></script>')
    research_pages(timelines, validation, sources, matches, samples)
    for name in ("label_vs_lab", "product_histories", "laws", "validation"):
        copyfile(DATA / (name + ".csv"), DOCS / (name + ".csv"))
        if name != "laws":
            export_json(name, read_csv(DATA / (name + ".csv")))
    build_screening()
    build_laws_json()
    build_search(samples)
    build_label_vs_lab(samples)
    build_retest_radar(json.loads((DATA / "retest_radar.json").read_text(encoding="utf-8")), sources)


def export_json(name, rows):
    (DOCS / (name + ".json")).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_screening():
    records = read_csv(DATA / "screening.csv")
    copyfile(DATA / "screening.csv", DOCS / "screening.csv")
    export_json("screening", records)
    rows = []
    for r in records:
        rows.append(f"""<tr><td>{esc(r["area"])} · {esc(r["city"])}</td>
<td>{esc(r["description"])}<span class="sub">{esc(r["item_id"])}</span></td>
<td>{ppm(r["highest_xrf_ppm"])}<span class="sub">{r["measurements"]} reading(s) · individual values {r["individual_readings"]}</span></td>
<td>{link("Data row " + r["source_row"], r["source_url"])}</td></tr>""")
    content = f"""<section class="wrap section" id="screening">
<p>{nav.SEARCH.link()}</p>
<div class="section-heading"><h1 class="page-title">{nav.SCREENING.label}</h1>
<p>{len(rows)} items in Pure Earth’s Paints category, September 2022–May 2023. Search the original descriptions, item IDs or locations. Product identities have not been inferred.</p></div>
<p class="notice">Highest X-ray fluorescence (XRF) reading per item. A reported zero cannot establish absence of lead. These screening results are separate from lab samples, legal comparisons and product histories.</p>
<p>{link("Screening CSV", "screening.csv")} · {link("Screening JSON", "screening.json")}</p>
<p class="sub">Filtered extract from {link("Rapid Market Screening dataset", records[0]["source_url"])} by Emily Nash, Aelita Sarysyan and Stephan Bose-O’Reilly, Pure Earth (2024), {link("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/")}. Open the workbook’s Data sheet at the cited row.</p>
{table(("Market", "Workbook description and item ID", "Highest XRF", "Source"), rows)}
</section>"""
    write_page(nav.SCREENING, content, parent=nav.DATABASE)


def build_laws_json():
    """Publish laws with an explicit entry even for countries without a verified rule."""
    laws = defaultdict(list)
    for row in read_csv(DATA / "laws.csv"):
        laws[row["country"]].append({**row, "date": date_label(row["effective_date"])})
    for s in read_csv(DATA / "samples.csv"):
        laws.setdefault(s["country"], [])
    laws = dict(sorted(laws.items()))
    (DOCS / "laws.json").write_text(json.dumps(laws, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def options(values, first):
    return f'<option value="">{esc(first)}</option>' + "".join(
        f'<option value="{esc(value)}">{esc(value)}</option>' for value in values
    )


def result_row(s):
    measured, status = comparison(s)
    name = display_brand(s)
    year = explore.time_label(s)
    kind = s["paint_type"]
    place = ", ".join(filter(None, (s["city"], s["country"])))
    claim = link(s["label_claim"] or s["label_raw"], s["label_source_url"]) if s["label_source_url"] else esc(s["label_status"])
    duplicate = "lab duplicate of " + esc(s["duplicate_of"]) if s["lab_duplicate"] == "true" else ""
    notes = " ".join(esc(s[k]) for k in ("match_note", "date_note") if s[k])
    brand = link("All results for this recorded name", brand_path(s["brand_key"])) if s["brand_key"] else ""
    coverage = f'<p class="coverage">{esc(s["country"])} {s["study_year"]} · {esc(s["coverage"])}</p>' if s["coverage"] else ""
    return f"""<article class="result"{attributes(s)}>
<div class="summary"><div><h2>{esc(name)}</h2><span class="sub">{esc(kind)} {duplicate}</span></div>
<div class="shade">{explore.swatch(s["colour"])}{esc(s["colour"] or "Colour unreported")}</div>
<div>{esc(s["country"])}<span class="sub">{year}</span></div>
<div><strong>{esc(measured)}</strong><span class="sub">{esc(status)}</span></div>
{link("PDF p. " + s["source_page"], s["source_url"])}</div>
<details><summary>Test details<span class="sr-only"> for {esc(s["sample_id"])}</span></summary>{coverage}
<div class="evidence">
<dl><dt>Sample ID</dt><dd>{link(s["sample_id"], explore.route(sample=s["sample_id"]))}</dd>
<dt>Purchase</dt><dd>{esc(place)} · {esc(s["purchase_period"] or "Date unreported")}</dd>
<dt>Study</dt><dd>{dated(s)} · {esc(s["ngo"])}</dd>
<dt>Laboratory</dt><dd>{esc(s["lab"] or "Unreported")}</dd></dl>
<dl><dt>Manufacturer</dt><dd>{esc(s["manufacturer_raw"] or "Unreported")}</dd>
<dt>Paint</dt><dd>{esc(s["paint_type_raw"] or kind)}</dd>
<dt>Label</dt><dd>{claim} {esc(s["claim_verdict"])}</dd>
<dt>Reading as printed</dt><dd>{esc(s["lead_ppm_raw"] or "Unreported")}</dd>
<dt>Rule at purchase</dt><dd>{esc(s["law_status"])}</dd></dl>
<div>{extra_evidence(s, expanded=True)}<p>{notes}</p>{brand}</div></div>
</details></article>"""


def results_page(samples, database):
    years = options(sorted({s["study_year"] for s in samples}, reverse=True), "All study years")
    types = options(sorted({" ".join(s["paint_type"].split()) for s in samples}), "All types")
    shades = options(sorted({s["colour"] for s in samples if s["colour"]}), "")
    count = sum(s["lab_duplicate"] != "true" for s in samples)
    dup = len(samples) - count
    if database:
        heading = nav.DATABASE.label
        intro = f"""Browse individual paint tests, check the original reports or download the data.</p>
<p>{count:,} physical samples and {dup} lab duplicates. {nav.SEARCH.link()} · {nav.VALIDATION.link()} · {nav.METHODOLOGY.link()}</p>
<p>{nav.CROSS_COUNTRY.link()} groups brands or manufacturers with samples above 90 ppm across countries. {nav.RETEST.link()}</p>
<div class="links resources">{nav.SCREENING.link()}
{link("Laws CSV", "laws.csv")}{link("Laws JSON", "laws.json")}</div><p class="fine">Brand searches here match brand text only. Scroll within the table to see all evidence."""
        lookup = f"""<div class="lookup">
<label>Country of purchase<select name="country" id="country">{options(explore.countries(samples), "All countries")}</select></label>
<label>Brand only<input type="search" name="brand" id="brand"></label>
<button class="primary" type="submit">Search</button></div>"""
        body = sample_table(samples, search=True)
    else:
        heading = nav.SEARCH.label
        intro = "Each result describes one sample. Companies may have reformulated since the test."
        lookup = explore.search_fields(samples)
        body = "".join(result_row(s) for s in samples)
    downloads = '<div class="links downloads"><a href="samples.csv" download>Download CSV</a><a href="samples.json" download>Download JSON</a></div>'
    return f"""<section class="wrap section results">
<h1 class="page-title">{heading}</h1><p>{intro}</p>
<form id="filters" role="search">{lookup}
<div class="refine"><details id="research"{' open' if database else ''}><summary>More filters<span id="active"></span></summary>
<div class="fields"><label>Paint type<select id="kind" name="kind">{types}</select></label>
<label>Colour<input id="colour" name="colour" type="search" list="shades"></label>
<datalist id="shades">{shades}</datalist>
<label>Manufacturer<input id="manufacturer" name="manufacturer" type="search"></label>
<label>Study / report year<select id="year" name="year">{years}</select></label>
<label>Study report<select id="report" name="report">{options(sorted({s["report_id"] for s in samples}), "All reports")}</select></label>
<label>Sample ID<input id="sample" name="sample" type="search"></label>
<label class="check"><input id="named" name="named" type="checkbox" value="1"> Named brands only</label></div></details>
<button class="clear" type="reset">Clear filters</button></div></form>
<p class="fine">{NOTICE} ppm means parts per million. Shades are illustrative. Some PDF hosts require a browser check.</p>
<div class="results-bar"><h2 id="result-count" tabindex="-1" aria-live="polite">{count} physical samples and {dup} lab duplicates</h2>
{downloads if database else nav.DATABASE.link()}</div>
<p id="latest" class="fine" hidden></p><p id="coverage" hidden></p>
<div id="empty" hidden><p>These reports cover selected products and dates. A missing result tells us nothing about safety.</p>
<p>Try a shorter brand name or another spelling. <a id="retry" href="{nav.SEARCH.href}">Browse all tested paints</a></p></div>
<div id="records">{body}</div>
<div class="pager" id="pager" hidden><button type="button" id="previous">Previous</button>
<span id="page"></span><button type="button" id="next">Next</button></div>
{"" if database else downloads}
<noscript>All rows are shown. Use your browser’s Find command to search by country, brand or sample ID.</noscript>
</section>"""


def build_search(samples):
    samples = sorted(samples, key=lambda s: (-int(s["test_year"]), s["country"], s["brand_raw"].casefold(), s["sample_id"]))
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
<p>{nav.SEARCH.link("../")}</p>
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
        target.write_text(document(f"{display} | Lead Paint Ledger", content, prefix="../", parent=nav.DATABASE), encoding="utf-8")
    for obsolete in (DOCS / "brands").glob("*.html"):
        if obsolete not in expected and re.fullmatch(r"[a-z0-9-]+-[a-f0-9]{12}\.html", obsolete.name):
            obsolete.unlink()
    for research in (False, True):
        content = results_page(samples, research)
        write_page(nav.DATABASE if research else nav.SEARCH, content, '<script defer src="search.js"></script>')
    copyfile(DATA / "samples.csv", DOCS / "samples.csv")
    export_json("samples", read_csv(DATA / "samples.csv"))


CLAIM_LABELS = {
    "Exceeds stated limit": ("over", "↑", "Above label limit"),
    "Within stated limit": ("within", "✓", "Within label limit"),
    "Inconclusive": ("unclear", "?", "Can’t tell from this result"),
    "": ("neutral", "—", "No number on label"),
}


def claim_row(s):
    name = link(s["brand_raw"], brand_path(s["brand_key"])) if s["brand_key"] else esc(display_brand(s))
    basis = s["claim_basis"]
    wording = esc(s["label_claim"])
    if basis == "quoted can wording":
        wording = f"“{wording}”"
    else:
        wording += f'<span class="sub">{esc(basis.capitalize())}</span>'
    style, symbol, label = CLAIM_LABELS[s["claim_verdict"]]
    reason = ""
    if style == "unclear":
        reason = ("The reading could fall on either side of 90 ppm." if s["censored"] == "true"
                  else "The units on the label cannot be compared directly with ppm by weight.")
    legal = ""
    if s["limit_in_force_ppm"]:
        legal = {
            "true": '<span class="sub over">Above the legal limit at purchase</span>',
            "false": '<span class="sub">At or below the legal limit at purchase</span>',
            "unknown": '<span class="sub">Legal comparison inconclusive</span>',
        }[s["above_limit"]]
    limit = ppm(s["limit_in_force_ppm"]) if s["limit_in_force_ppm"] else esc(s["law_status"])
    place = ", ".join(filter(None, (s["city"], s["country"])))
    purchase = " · ".join(dict.fromkeys(filter(None, (place, s["purchase_period"], s["purchase_raw"]))))
    evidence = f"""<details><summary>Details</summary><dl>
<dt>Sample ID</dt><dd>{esc(s["sample_id"])}</dd>
<dt>Purchase</dt><dd>{esc(purchase)}</dd>
<dt>Dates</dt><dd>{dated(s)} · Manufacture as printed · {esc(s["manufacture_raw"] or "Unreported")}</dd>
<dt>Manufacturer</dt><dd>{esc(s["manufacturer_raw"] or "Undisclosed")}</dd>
<dt>NGO</dt><dd>{esc(s["ngo"])}</dd>
<dt>Laboratory</dt><dd>{esc(s["lab"])}</dd>
<dt>Label evidence</dt><dd>{link(basis.capitalize(), s["label_source_url"])}</dd>
<dt>Law at purchase</dt><dd>{limit} {law_link(s)}</dd></dl></details>"""
    return f"""<tr data-named="{s["brand_status"]}" data-id="{esc(s["sample_id"])}" data-verdict="{style}">
<td><strong>{name}</strong><span class="sub">{esc(s["colour"])} · {esc(s["paint_type"])}</span></td>
<td>{esc(s["country"])}<span class="sub">{dated(s)}</span></td>
<td>{wording}</td><td><strong class="{style}">{esc(s["lead_ppm_raw"])} ppm</strong></td>
<td><strong class="{style}"><span aria-hidden="true">{symbol}</span> {label}</strong>
{f'<span class="sub">{reason}</span>' if reason else ""}{legal}</td>
<td>{link("PDF p. " + s["source_page"], s["source_url"])}{evidence}</td></tr>"""


def build_label_vs_lab(samples):
    matches = label_comparisons(samples)
    numeric = sum(bool(s["claim_verdict"]) for s in matches)
    rows = [claim_row(s) for s in matches]
    content = f"""<section class="wrap section" id="claims">
<div class="section-heading"><h1 class="page-title">{nav.CLAIMS_TITLE}</h1>
<p>Compare what the can said with what the lab measured in the same sample.</p>
<p class="sub">{numeric} claims give a numeric limit. “No number on label” means the report recorded a claim without a numeric lead limit. Samples without a recorded claim are excluded. A reading alone cannot prove intentional addition. Legal limits are checked separately at purchase.</p></div>
<p>{link("Claims CSV", "label_vs_lab.csv")} · {link("Claims JSON", "label_vs_lab.json")}</p>
{table(("Product", "Country and date", "Wording on can", "Lab result", "Comparison", "Source"), rows, stacked=True)}
<p class="notice">{NOTICE}</p>
</section>"""
    write_page(nav.CLAIMS, content)


def shortlist_table(ranked, sources):
    items = []
    for r in ranked:
        reports = " · ".join(link(f'{sources[key]["year"]} p. {page}', url)
                             for key, page, url in r["test_sources"])
        laws = " · ".join(link(name, url) for name, url in r["law_sources"])
        items.append(f"""<tr data-search="{esc(r['brand'])} {esc(r['country'])}">
<td><strong>{link(r["brand"], brand_path(r["brand_key"]))}</strong>
<span class="sub">{esc(r["manufacturer"] or "Manufacturer undisclosed")}</span></td>
<td>{esc(r["country"])}</td><td>{r["last_test_year"]}<span class="sub">{esc(r["year_basis"].capitalize())} year</span></td>
<td><strong>{r["last_above_count"]} of {r["last_test_rows"]}</strong></td>
<td>No newer test in this collection</td>
<td>{reports}<details><summary>Law</summary>{laws}</details></td></tr>""")
    return table(("Brand", "Country", "Latest year", "Above legal limit", "Reason to retest", "Evidence"), items, stacked=True)


def radar_table(rows, sources):
    result = []
    for r in rows:
        name = link(r["brand"], brand_path(r["brand_key"]))
        where = esc(r["country"])
        identity = esc(r["manufacturer"].split(",", 1)[0]) if r["manufacturer"] else "Manufacturer undisclosed"
        date = r["last_test_year"]
        latest = f'{r["year_basis"].capitalize()} year · latest in this ledger'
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
<td>{outcome}<span class="sub">{" · ".join(link(name, url) for name, url in r["law_sources"])}</span><span class="sub">{r["last_test_rows"]} sample(s) in that report year</span></td>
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


def history_tables():
    groups = defaultdict(list)
    for r in read_csv(DATA / "product_histories.csv"):
        groups[r["sample_id"]].append(r)
    verified, disputed = [], []
    for key, rows in groups.items():
        row = rows[0]
        dest = disputed if row["status"] == "disputed" else verified
        readings = "<br>".join(history_line(r) for r in rows)
        dest.append(f'<tr><td>{esc(row["country"])} · {esc(row["product"])} · {esc(row["colour"])}'
                    f'<span class="sub">{key} · {esc(row["paint_type"])}</span></td><td>{readings}</td></tr>')
    cols = ("Product and colour", "Earlier study → 2023 test")
    return f"""<h2>Product histories ({len(verified)})</h2>
<p>These comparisons come from the reports. A colour family can include different shades. Earlier readings without their own sample link are comparison evidence only. A reading below 200 ppm cannot resolve a 90 ppm comparison.</p>
<p>{link("History CSV", "product_histories.csv")} · {link("History JSON", "product_histories.json")}</p>
{table(cols, verified)}
<h3>Disputed record · excluded from product histories</h3>{table(cols, disputed)}"""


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
    ranking = shortlist_table(ranked, sources) if ranked else "<p>No entries meet this criterion in the reports collected in this ledger.</p>"
    older = radar_table(pre_law, sources) if pre_law else "<p>No entries in the reports collected in this ledger.</p>"
    variants_block = variant_review_section(rows, sources)
    content = f"""<section class="wrap section">
<div class="section-heading"><h1 class="page-title">{nav.RETEST.label}</h1>
<p>In the latest study we have for each brand in a country, at least one sample was above the legal limit at the time. We show the oldest results first. A new test could tell us whether the paint has changed.</p>
<p class="sub">Other tests may exist outside this collection. We use the study year when a lab year is unconfirmed. The partial Bangladesh 2025 list is excluded from rankings. These candidates carry no official priority or assessment of current danger.</p></div>
<p class="links related"><a href="#histories">Product histories</a><a href="#pre-law">Before a law took effect</a>
<a href="#variants">Name variants</a><a href="#all-brands">All recorded names</a></p>
<section id="shortlist"><h2>Shortlist ({len(ranked)})</h2>
{ranking}</section>
<p class="notice">{NOTICE}</p>
<section id="histories">{history_tables()}</section>
<h2>Before a law took effect</h2>
<details id="pre-law" class="match"><summary>{len(pre_law)} recorded names above 90 ppm before a law took effect, with no later report in this ledger</summary>
<p class="sub">These recorded names had at least one sample above 90 ppm before a binding limit took effect for that paint type and have no later report in this ledger for this recorded name.</p>
{older}</details>
<div id="variants">{variants_block}</div>
<div class="section-heading radar-heading" id="all-brands"><h2>All country and recorded-name entries ({len(rows)})</h2>
<p>When multiple reports in this ledger give samples for the same latest report year, the results include those records together.</p></div>
<div id="all-names">{countries}</div>
</section>"""
    write_page(nav.RETEST, content)


if __name__ == "__main__":
    main()
