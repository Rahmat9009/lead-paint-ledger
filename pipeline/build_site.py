"""Build the GitHub Pages site from audited local data."""

from datetime import date
from decimal import Decimal
from html import escape
import json

from pipeline.common import DATA, ROOT, read_csv

DOCS = ROOT / "docs"
WHO = "https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint"
UNEP = "https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint"
DEMO_URL = "https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf"
NOTICE = "This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing."


def esc(value):
    return escape(str(value))


def link(text, url):
    return f'<a href="{esc(url)}">{esc(text)}</a>'


def date_label(value):
    day = date.fromisoformat(value)
    return f"{day.day} {day:%B %Y}"


def ppm(value):
    return f"{Decimal(value):,f} ppm" if value != "" else "Unreported"


def percent(count, n):
    return f"{100 * count / n:.0f}%"


def document(title, main, *, prefix="", script=""):
    nav = "".join(link(label, prefix + href) for label, href in (
        ("Timelines", "index.html#timelines"), ("Cross-country", "index.html#cross-country"),
        ("Validation", "index.html#validation"),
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
<footer class="footer"><div class="wrap"><strong>Lead Paint Ledger</strong>{link("Source code and data", "https://github.com/Rahmat9009/lead-paint-ledger")}</div></footer>
</body>
</html>
"""


def sample_table(samples, outcome_heading="Lead at purchase"):
    body = []
    for s in samples:
        place = ", ".join(filter(None, (s["city"], s["country"])))
        measured = ppm(s["lead_ppm"]) if s["lead_ppm"] else (
            s["lead_ppm_raw"] + (" ppm" if s["lead_ppm_raw"].startswith(("<", "≤")) else "")
            if s["lead_ppm_raw"] else "Unreported"
        )
        status = s["law_status"].capitalize()
        if s["law_status"] == "before":
            status = "No binding limit in force at purchase"
        if s["limit_in_force_ppm"]:
            status = {"true": "Above ", "false": "At or below ", "unknown": "Unknown relative to "}[s["above_limit"]]
            status += ppm(s["limit_in_force_ppm"])
        body.append(f"""<tr>
<td><strong>{esc(s["brand_raw"] or "Brand undisclosed")}</strong>
<span class="sub">{esc(s["manufacturer_raw"])}</span>
{f'<span class="sub">{esc(s["match_status"])}</span>' if s["match_status"] == "possible match – needs review" else ""}</td>
<td>One sample · {esc(s["colour"] or "colour unreported")}<span class="sub">{esc(s["paint_type"])}</span></td>
<td>{esc(place)}<span class="sub">{esc(s["purchase_period"])} · {esc(s["study_year"])} study</span></td>
<td>{esc(s["ngo"])}<span class="sub">Lab: {esc(s["lab"] or "unreported")}</span></td>
<td class="numeric">{esc(measured)}<span class="sub">{esc(status)}</span></td>
<td>{link("PDF p. " + s["source_page"], s["source_url"])}</td></tr>""")
    return table(("Brand / manufacturer", "Paint sample", "Purchase / study", "Study team / lab", outcome_heading, "Source"), body)


def table(headers, rows):
    cols = "".join(f'<th scope="col">{esc(header)}</th>' for header in headers)
    return f'<div class="scroll-table" tabindex="0" role="region" aria-label="{esc(headers[0])} table"><table><thead><tr>{cols}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def study_row(study, limit):
    n, count, unknown = study["n"], study["benchmark_above"], study["benchmark_unknown"]
    legal_n = study["legal_n"]
    note = {
        "before": "Before the law · no binding limit in force at purchase",
        "after": "After the law",
        "partly dated": "Some purchase dates unresolved",
        "undated": "Purchase dates unresolved",
    }[study["period"]]
    start, end = study["first_purchase"], study["last_purchase"]
    dates = study["reported_purchase"]
    if start and end and study["period"] != "partly dated" and dates == start and start != end:
        dates = f"{date_label(start)} to {date_label(end)}"
    if legal_n:
        legal = f'<p class="sub">Binding comparison: <b>{study["legal_above"]}/{legal_n}</b> above {limit} ppm'
        if study["legal_unknown"]:
            legal += f' · {study["legal_unknown"]} result unknown'
        if legal_n != n:
            legal += f' · limit applicability unresolved for {n - legal_n} samples'
        legal += "</p>"
    else:
        legal = ""
    details = ""
    if study["brands"]:
        summary = f'{len(study["brands"])} named brand records with samples above {limit} ppm'
        rows = [sample for brand in study["brands"] for sample in brand["samples"]]
        details = f'<details><summary>{summary}</summary>{sample_table(rows)}</details>'
    if study["unnamed_above"]:
        details += f'<p class="sub">The report leaves brands undisclosed for {study["unnamed_above"]} sample results above the limit.</p>'
    return f"""<li class="study">
<div class="study-top"><div><p class="study-date">{link(study["year"] + " study", study["url"])}</p>
<p class="sub">{esc(dates)}</p><p class="sub">{esc(note)}</p></div>
<p class="study-total"><strong>{count}/{n}</strong> <span>{percent(count, n)}</span></p></div>
<div class="track" aria-hidden="true"><span style="width: {100 * count / n:.2f}%"></span></div>
{f'<p class="sub">{unknown} result unknown at {limit} ppm</p>' if unknown else ""}
{legal}{details}</li>"""


def country_card(entry):
    law, country = entry["law"], entry["country"]
    limit = law["limit_ppm"]
    law_url = f'{law["source_url"]}#page={law["source_page"].split("-")[0]}'
    cards = "".join(study_row(study, limit) for study in entry["studies"])
    return f"""<article class="country" id="{country.lower().replace(" ", "-")}">
<h3>{esc(country)}</h3>
<p class="law"><span>{limit} ppm</span> {link("Effective " + date_label(law["effective_date"]), law_url)}</p>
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
        ipen = r["ipen_check"]
        if ipen != "UNVERIFIED":
            ipen += f' · {r["ipen_n"]} samples · {r["ipen_percent_above_90"]}% above 90 · {ppm(r["ipen_max_ppm"])} max'
        body.append(f"""<tr>
<td>{report_link}<span class="sub">{esc(source["year"])} · {esc(r["scope"])}</span></td>
<td>{esc(r["extracted_n"])} samples · {esc(r["extracted_above_90"])} above 90 ppm
<span class="sub">{esc(r["extracted_percent_above_90"])}% · {ppm(r["extracted_max_ppm"])} max</span>
{f'<span class="sub">{esc(r["extracted_unknown_at_90"])} unknown at 90 ppm</span>' if int(r["extracted_unknown_at_90"]) else ""}</td>
<td>{esc(r["report_n"])} samples · {esc(reported_above)} above 90 ppm<span class="sub">{ppm(r["report_max_ppm"])} max</span></td>
<td>{esc(r["report_check"])}</td><td>{esc(ipen)}</td></tr>""")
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
<p>Brands and manufacturers with samples above 90 ppm in at least two countries, grouped by paint type. This is a shared numerical benchmark. Purchase-time limits appear with each sample.</p></div>
{"".join(groups) or "<p>No matches in the published dataset.</p>"}
</section>"""


def home(timelines, validation, sources, matches):
    cards = "".join(country_card(entry) for entry in timelines)
    audit = validation_table(validation, sources)
    squares = '<span class="square high"></span>' * 30 + '<span class="square"></span>' * 32
    return f"""<section class="hero">
<div class="wrap hero-inner"><div class="intro">
<h1>Lead Paint Ledger<span class="h1-sub">What happened after the lead paint laws?</span></h1>
<p>The Lead Paint Alliance sought laws in every country by 2020. At year-end, 79 countries (41%) had confirmed binding controls. {link("UNEP 2020 update", UNEP)}</p>
<p>Binding controls were confirmed by 48% of countries (WHO, as of 16 January 2024). {link("WHO indicator", WHO)}</p>
<a class="primary" href="#timelines">Explore the timelines <span aria-hidden="true">↓</span></a>
</div><figure class="spotlight">
<figcaption><span class="kicker">NEPAL · JUL–AUG 2021</span>
<strong>30 of 62</strong><span>samples above the 90 ppm limit</span></figcaption>
<div class="squares" aria-hidden="true">{squares}</div>
<p class="spot-note">One golden yellow SMART sample bought in Bhardaha, Saptari, and tested by NESS measured <b>22,850.17 ppm</b>.</p>
{link("Check sample NPL 2 · PDF p. 43", DEMO_URL + "#page=43")}
</figure></div>
</section>
<section class="wrap section" id="timelines" aria-labelledby="timeline-title">
<div class="section-heading"><h2 id="timeline-title">Law vs reality</h2>
<p>Share of solvent-based household paint samples above each country’s eventual limit. Each study shows its own sample count. Legal comparisons apply only where the limit was in force for the sample.</p></div>
<div class="country-grid">{cards}</div></section>
{cross_country_section(matches)}
<section class="wrap section" id="validation" aria-labelledby="validation-title">
<div class="section-heading"><h2 id="validation-title">Validation</h2>
<p>Compare extracted sample counts, results strictly above 90 ppm, and maximums with the published reports. The October 2024 IPEN database PDF is pending verification.</p></div>
{audit}
<p class="sub">{link("See the source pages and discrepancies", "https://github.com/Rahmat9009/lead-paint-ledger/blob/main/VERIFY.md")}</p>
</section>
<section class="wrap section" id="methods" aria-labelledby="methods-title">
<div class="section-heading"><h2 id="methods-title">Methods &amp; limits</h2></div>
<div class="method-grid">
<div><h3>Sampling</h3><p>NGOs bought paints by convenience, often selecting specific brands and bright colours. The shares describe the samples in each study. Companies may have reformulated since purchase.</p></div>
<div><h3>Measurements</h3><p>Results below a detection or reporting limit stay censored. If the reporting limit lies above the comparison threshold, the result is unknown at that threshold. Exact equality is counted at the threshold.</p></div>
<div><h3>Dates and identities</h3><p>We apply scope, effective dates and stock transitions to the purchase period. Matching uses normalized brand names, plus manufacturers where reported. Conflicting or undisclosed identities remain separate.</p></div>
</div>
<p class="notice">{NOTICE}</p>
</section>"""


def main():
    timelines = json.loads((DATA / "timelines.json").read_text(encoding="utf-8"))
    validation = read_csv(DATA / "validation.csv")
    sources = {row["report_id"]: row for row in read_csv(DATA / "source_manifest.csv")}
    matches = json.loads((DATA / "cross_country.json").read_text(encoding="utf-8"))
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(document("Lead Paint Ledger", home(timelines, validation, sources, matches)), encoding="utf-8")


if __name__ == "__main__":
    main()
