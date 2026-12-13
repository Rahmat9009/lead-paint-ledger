"""Real Lead Paint Ledger content shared by every design study.

Copied verbatim from docs/ (index.html, search.html, label-vs-lab.html,
retest-radar.html, brands/sinag-paint-aerosol-a0a2af938a58.html) as built at
commit 14c79de. Explorer figures are computed exactly as docs/ledger.js computes
its tooltip text from docs/laws.json and docs/samples.json. Do not edit numbers
or wording here; change the data and rebuild docs/ instead.
"""

DEMO_URL = "https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf"
UNEP = "https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint"
WHO = "https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint"
DOCS = "../../docs/"
NOTICE = "This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing."

NAV = [
    ("Timelines", DOCS + "index.html#timelines"),
    ("Cross-country", DOCS + "index.html#cross-country"),
    ("Search", DOCS + "search.html"),
    ("Label vs Lab", DOCS + "label-vs-lab.html"),
    ("Re-test radar", DOCS + "retest-radar.html"),
    ("Validation", DOCS + "index.html#validation"),
    ("Methods", DOCS + "index.html#methods"),
]

HERO = {
    "kicker": "1,161 physical samples / 21 reports / 6 countries",
    "title": "What happened after the lead paint laws?",
    "deck": "Even after the Philippines phased in its ban, a spray paint labelled “Lead Free” measured 78,000 ppm against a 90 ppm limit.",
    "unep": "The Lead Paint Alliance sought laws in every country by 2020. At year-end, 79 countries (41%) had confirmed binding controls.",
    "unep_link": ("UNEP 2020 update", UNEP),
    "who": "Binding controls were confirmed by 48% of countries (WHO, as of 16 January 2024).",
    "who_link": ("WHO indicator", WHO),
    "spot_kicker": "Philippines · May–Jul 2023",
    "spot_count": "20 of 46",
    "spot_count_text": "confirmed above 90 ppm; 26 unresolved (reported as <100 or <200)",
    "spot_above": 20,
    "spot_unresolved": 26,
    "spot_note": "One yellow Sinag Paint Aerosol spray sample (manufactured May 2022, bought 2023, tested by SGS Forensic Laboratories) carried a “Lead Free” label yet measured 78,000 ppm.",
    "spot_link": ("Check sample PH-36 · PDF p. 30", DEMO_URL + "#page=30"),
    "cta": ("Explore by country", "#explore"),
}

ENTRIES = [
    {
        "title": "Search paint samples",
        "text": "Browse dated samples from the original NGO lab reports.",
        "figure": "1,161",
        "figure_label": "samples (+ 3 lab duplicates)",
        "href": DOCS + "search.html",
        "action": "Search samples",
    },
    {
        "title": "Label vs Lab",
        "text": "17 samples with reported lead-related claims and a measurement above the applicable limit — an index of published observations distinguishing quoted can wording (11 samples) from report-coded answers (6 samples).",
        "figure": "17",
        "figure_label": "samples with a lead-related label claim above the limit",
        "href": DOCS + "label-vs-lab.html",
        "action": "Open Label vs Lab",
    },
    {
        "title": "Re-test radar",
        "text": "Follow-up queue limited to the reports collected in this ledger. Each row reflects the latest report in this ledger for this recorded name, not an exhaustive check of all public testing worldwide.",
        "figure": "134",
        "figure_label": "recorded names in the follow-up queue",
        "href": DOCS + "retest-radar.html",
        "action": "Open Re-test radar",
    },
]

EXPLORE_INTRO = "Select a country for legal dates, study results and individual samples. Kenya has no eligible post-law study in this ledger."

# name, household limit, effective date, reports, physical samples,
# latest post-law study (year, above, n) or None, before (above, n), after all types (above, n)
COUNTRIES = [
    ("Bangladesh", 90, "September 2018", 3, 125, (2021, 15, 49), (49, 62), (15, 49)),
    ("India", 90, "2 November 2017", 10, 609, (2025, 46, 51), (382, 439), (100, 110)),
    ("Kenya", 90, "2018", 1, 51, None, (34, 49), None),
    ("Nepal", 90, "20 June 2015", 4, 119, (2021, 37, 83), (19, 25), (37, 83)),
    ("Philippines", 90, "1 January 2017", 2, 131, (2023, 20, 46), None, (105, 131)),
    ("Sri Lanka", 600, "1 January 2013", 3, 126, (2021, 0, 17), (13, 19), (26, 73)),
]


def pct(above, n):
    return round(100 * above / n)


def country_slug(name):
    return name.lower().replace(" ", "-")


TIMELINE_INTRO = "Share of solvent-based household paint samples above each country’s eventual limit. Each study shows its own sample count. These shares are not national averages. Legal comparisons apply only where the limit was in force for the sample."

PH = {
    "country": "Philippines",
    "limit": "90 ppm",
    "effective": "Effective 1 January 2017",
    "effective_short": ("1 Jan 2017"),
    "law_url": "https://air.emb.gov.ph/wp-content/uploads/2025/01/NSOBER-2016-2021-fin-1-1.pdf#page=192",
    "context": "DENR DAO 2013-24 phased out lead >90 ppm in decorative paints by 31 December 2016 (effective 1 January 2017) and in industrial paints by 31 December 2019 (effective 1 January 2020). Earlier reports awaiting sample extraction: 2013, 2015 and 2017. The 2023 report (p. 20) describes the 2017 decorative study as after the phase-out (those report-level figures — 61% of 122 decorative paints >90 ppm in 2013 and 23% of 104 in 2017 — are kept out of the sample totals). In 2023, beyond the 9 decorative samples below, 5/17 industrial, 1/6 anticorrosive, and 12/14 spray samples also exceeded 90 ppm; in 2020–2022, 85 of 100 XRF-screened imported spray paints were confirmed >90 ppm.",
    "study": "2023 study",
    "study_url": DEMO_URL + "#page=28",
    "purchase": "May–July 2023",
    "phase": "After the law",
    "above": 2,
    "n": 9,
    "below": 0,
    "censored": 0,
    "unresolved": 7,
    "total_text": "22% measured above",
    "counts": "At 90 ppm: 2 measured above · 0 measured at or below · 0 censored below · 7 unresolved",
    "binding": "Binding comparison (9 samples): 2 measured above 90 ppm · 0 measured at or below · 0 censored below · 7 unresolved",
    "brands_summary": "View named brands · 2 named brand records with samples above 90 ppm",
}

# Sample rows exactly as docs/ shows them.
PH_SAMPLES = [
    {
        "brand": "Rigid (Quick Dry Enamel)", "brand_href": DOCS + "brands/rigid-e8120747df03.html",
        "colour": "Yellow", "type": "solvent-based home use", "place": "Philippines",
        "when": "2023-06-16 · 2023 study", "ngo": "EcoWaste Coalition with IPEN",
        "lab": "SGS Forensic Laboratories", "ppm": "17,000 ppm", "status": "Measured above 90 ppm",
        "claim": None, "page": "PDF p. 29", "url": DEMO_URL + "#page=29",
    },
    {
        "brand": "Unitek Paint (Quick Dry Enamel)", "brand_href": DOCS + "brands/unitek-paint-daffa66590ed.html",
        "colour": "Yellow", "type": "solvent-based home use", "place": "Philippines",
        "when": "2023-06-24 · 2023 study", "ngo": "EcoWaste Coalition with IPEN",
        "lab": "SGS Forensic Laboratories", "ppm": "15,000 ppm", "status": "Measured above 90 ppm",
        "claim": None, "page": "PDF p. 30", "url": DEMO_URL + "#page=30",
    },
]

BRAND = {
    "name": "Sinag Paint Aerosol",
    "scope": "Philippines · 2023 · Manufacturer not reported",
    "summary": "2 dated samples. The table includes measured-above, measured-at-or-below, censored-below, and unresolved results relative to documented limits, where applicable.",
    "footnote": "Companies may have reformulated since these samples were bought.",
    "live": DOCS + "brands/sinag-paint-aerosol-a0a2af938a58.html",
}

BRAND_SAMPLES = [
    {
        "brand": "Sinag Paint Aerosol", "brand_href": None,
        "colour": "Green", "type": "spray", "place": "Philippines",
        "when": "May–July 2023 · 2023 study", "ngo": "EcoWaste Coalition with IPEN",
        "lab": "SGS Forensic Laboratories", "ppm": "13,000 ppm", "status": "Measured above 90 ppm",
        "claim": ("Lead Free", DEMO_URL + "#page=30"), "page": "PDF p. 30", "url": DEMO_URL + "#page=30",
    },
    {
        "brand": "Sinag Paint Aerosol", "brand_href": None,
        "colour": "Yellow", "type": "spray", "place": "Philippines",
        "when": "May–July 2023 · 2023 study", "ngo": "EcoWaste Coalition with IPEN",
        "lab": "SGS Forensic Laboratories", "ppm": "78,000 ppm", "status": "Measured above 90 ppm",
        "claim": ("Lead Free", DEMO_URL + "#page=30"), "page": "PDF p. 30", "url": DEMO_URL + "#page=30",
    },
]

AI_LABEL = "AI illustration — no real brands"
