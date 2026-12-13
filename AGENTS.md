# AGENTS.md — Lead Paint Ledger (Blind Spot Hackathon build instructions)

Working name: **Lead Paint Ledger**. The team may rename it; if they do, update the README and site title.

You are the coding agent. Work autonomously. Do not stop to ask questions: when something is unclear, choose the safer option, write it in `DECISIONS.md`, and continue. The humans may be away (one is sitting an exam). Keep `PROGRESS.md` short and current.

**Deadline:** Sunday 13 December 2026, 06:00 AoE = **21:00 Qatar time**. The humans need the last 2 hours to record a 2–3 minute demo video and submit, so **everything must be committed and pushed by 18:30 Qatar time**. If time is short, stop after Layer 1 and polish it.

---

## 1. What we are building

A searchable, **dated**, brand-level record of lead in paint, built from NGO lab-test reports that today sit in separate country PDFs.

**The story (After the headlines):**
- The UN Environment Programme and WHO's Lead Paint Alliance set a goal for every country to have lead paint laws by 2020. At the end of 2020 only 79 countries (41%) had binding limits.
- WHO's latest figure is 48% of countries with legally binding controls as of 16 January 2024. In October 2026 WHO said fewer than half of countries had confirmed controls, and that lead exposure causes more than 3.5 million deaths a year.
- NGO studies keep finding lead paint on shelves, even in countries that already have a law. Each study makes the news for a day, names brands, then disappears. Nobody tracks whether the same brands keep failing after a law takes effect.

**What already exists, and how we differ** (state this honestly in the README):
- IPEN's "Database of IPEN Country Studies on Lead in Paint" (PDF, about 60 countries): **one row per country study** (percent over 90/600/10,000 ppm, max, min, binding limit, number of paints, study year). No brands, no individual samples.
- IPEN's results map and Our World in Data's chart: country level only.
- LEEP paint studies: brands are usually anonymised.
- detectlead.com: an open database including some brand-named entries from other sources. Check what it covers and state the difference precisely; don't guess.
- **Our gap:** sample-level, brand-named, dated rows across countries and across repeat studies in the same country, compared with the legal limit **in force at the time of purchase**.

---

## 2. Three layers (finish and commit each before the next)

1. **Layer 1 (must have): "Law vs reality" timelines.** Pick 3–4 countries that have **two or more IPEN-partner studies** with a lead paint law taking effect **between** them (strong candidates to check: Bangladesh, India, Philippines, Thailand, Indonesia, Nepal, Sri Lanka). For each country, extract every sample row from each study and show, with dates: the share of samples above the limit before vs after the law, and each brand that had samples above the limit **after** the law took effect.
2. **Layer 2: more countries.** Extend to 10–15 English reports with brand-level tables. Add a cross-country view: brands or manufacturers that had samples above 90 ppm in **two or more countries** (for example, multinational brands).
3. **Layer 3: search and downloads.** Search by brand, manufacturer, country or year. CSV/JSON download of the full dataset. A page per brand showing **all** its samples (passes and fails), so the view is balanced.

---

## 3. Hackathon rules

- The project was started after kickoff. Do not copy code or data from older projects.
- Keep full git history. Commit after every meaningful step with clear messages. Never force-push or rewrite history.
- AI use must be declared in the README (section 10).
- Build the dataset from the source PDFs yourself. Do not import an existing compiled dataset as your own work (you may compare against IPEN's country database for validation).

---

## 4. Honesty rules (judges score Honesty directly)

1. Every result names what it is: "**one sample** of [colour] [type] paint, bought in [city/country] in [year], tested by [NGO] (lab: [lab])". Never present a sample as the brand's whole product line or as current.
2. Compare a sample only against the legal limit **in force when it was bought**. If no binding limit was in force then, say "no binding limit in force at purchase", not "violation".
3. Never use the words "offender", "violator", "illegal" or "guilty". Use: "had N sample(s) above X ppm in studies from [years]".
4. A brand counts as failing in more than one study only if it had a sample above the limit in **two or more separately dated studies**. Show the dates.
5. Values reported as below a detection or reporting limit (e.g. "<60", "<90", "<200", "ND") stay **censored**: keep the raw value and the bound, and never treat them as zero or as exceedances. A censored value counts as at or below a limit ONLY if its bound is at or below that limit (e.g. "<60" vs 90); otherwise it is unresolved. Always display the bound (e.g. "<60 ppm (below 90)") and show measured-above, measured-at-or-below, censored-below, and unresolved counts separately.
6. Match brands across reports only when the normalised brand name matches **and** the manufacturer matches where both reports give one. Otherwise mark "possible match – needs review". Keep anonymised brands ("Brand A") anonymised.
7. State that NGO samples are purchased by convenience, not random sampling, so shares are **not** national averages.
8. Show passes as well as fails for every brand. Note that companies may have reformulated since a study.
9. No health advice. Show on every brand and search page: "This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing."
10. Never invent a number, date, law or link. Write UNVERIFIED and leave it out of claims if you could not confirm it from a source.
11. Date the hook figures exactly: "48% of countries (WHO, as of 16 January 2024)". Do not write "in 2026" for that figure.

---

## 5. Sources

- English list of country reports: https://ipen.org/documents/lead-paint-country-based-studies
- IPEN research overview: https://ipen.org/node/2609
- IPEN country database (for validation): https://ipen.org/wp-content/uploads/2024/10/database_of_ipen_country_studies_on_lead_in_paint_october_2024.pdf (if moved, find the latest "Database of IPEN Country Studies on Lead in Paint")
- WHO legally binding controls on lead paint: https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint
- UNEP 2020 global status update (79 countries, 41%): https://unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint
- WHO / UN News October 2026: https://news.un.org/en/story/2026/10/1168600

Steps:
1. Build `data/source_manifest.csv`: country, year, language, title, URL, paint type (solvent-based home use / spray / industrial / water-based), whether it has a sample-level table with brand names, and the table pages.
2. Download the English PDFs you need into `sources/`. Record the sha256 hash and page count in `SOURCES.md`.
3. If a download is blocked, do not work around it. Add it to `TODO_DOWNLOADS.md` with the URL so a human can download it.
4. Use only reports in English (or with English appendix tables). Keep paint types separate. Layer 1 should use solvent-based paints for home use.

**Laws and dates:** take each country's limit and its effective date from the reports themselves (they usually describe the national standard) or from WHO/UNEP. Record the exact source and page in `data/laws.csv` (country, limit_ppm, scope, adopted_date, effective_date, source_url, source_page). If an effective date is uncertain, mark it UNVERIFIED and don't use it for before/after comparisons.

---

## 6. Tech stack

- Python 3.11+: `pdfplumber`, `pymupdf`, `pandas`, `rapidfuzz`, `pytest`.
- Static site in `docs/` (plain HTML/CSS/vanilla JS, no build step) for GitHub Pages. Load Chart.js from cdnjs.cloudflare.com only if needed.
- No paid APIs and no API keys in the repo. If a table is an image, extract it with PyMuPDF and transcribe it; mark those rows `extraction_method = image` and list them in `VERIFY.md`.

Repo layout:

```
lead-paint-ledger/
  AGENTS.md CLAUDE.md README.md PROGRESS.md DECISIONS.md SOURCES.md VERIFY.md DEMO.md TODO_DOWNLOADS.md
  sources/            # downloaded PDFs (do not modify)
  data/
    source_manifest.csv  laws.csv
    extracted/          # one CSV per report, rows exactly as printed
    samples.csv         # all reports combined and normalised
    brands.csv          # brand normalisation and matches
    validation.csv      # our counts vs report summary vs IPEN database
  pipeline/  extract.py  normalize.py  validate.py  analyze.py  build_site.py
  tests/
  docs/               # website
```

---

## 7. Data model

**samples.csv (one row per tested paint):**
`sample_id, report_id, country, study_year, purchase_period, city, ngo, lab, paint_type, brand_raw, brand_key, manufacturer_raw, manufacturer_key, colour, lead_ppm_raw, lead_ppm (number or empty), censored (true/false), censor_limit_ppm, label_claim (e.g. "lead-free" if printed), limit_in_force_ppm (empty if none), above_limit (true/false/censored_below/unknown), above_90, above_600, above_10000, source_page, extraction_method`

**Validation (important, it's our proof of accuracy):** for each report, compare our extracted data with (a) the report's own stated totals (number of paints, number/percent above 90 ppm, maximum ppm) and (b) the matching row in IPEN's country database. Write `data/validation.csv` and show it on the site. Any mismatch goes to `VERIFY.md` with page numbers. **Never edit extracted values to force a match.**

---

## 8. Website (`docs/`)

1. **Header:** "Lead Paint Ledger: what happened after the lead paint laws?" plus the dated hook in two sentences.
2. **Law vs reality timelines (Layer 1):** one card per country showing: study dates, law effective date, share above the limit before vs after (with n), and the brands with samples above the limit after the law (dated, linked to the source page).
3. **Cross-country view (Layer 2):** brands or manufacturers with samples above 90 ppm in 2+ countries.
4. **Search (Layer 3):** brand, manufacturer, country, year; results table; CSV/JSON download; brand pages with all samples.
5. **Validation:** our counts vs the reports vs the IPEN database, per report.
6. **Methods & limits:** sampling isn't random, censored values, brand matching rules, law dates, what the tool does not say.
7. Accessibility basics: real tables, labelled inputs, good contrast, works on mobile.

---

## 9. The demo finding

During Layer 1, find the **single clearest dated fact** a judge can check in 60 seconds, for example: "Country X's 90 ppm limit took effect in YEAR. In the YEAR+N study, M of N paints were still above it, including brand B (page P)." Write it at the top of `DEMO.md` and the README, with the PDF page. Verify it by re-reading the page. If it fails verification, pick another.

---

## 10. README.md and DEMO.md

README sections: What it is · After the headlines (dated hook) · What we found (Layer 1 timelines, then Layer 2) · What already exists and how we differ · How it works · Validation results · Limits · How to run · Sources · **AI tools used**: research and idea checking with ChatGPT, Claude, Gemini and Perplexity; code written with [name the agent, e.g. Claude Code or Codex]; any AI-transcribed rows are labelled and listed in VERIFY.md. · "All code and data in this repo were created during the Blind Spot Hackathon (12–13 December 2026)."

DEMO.md: a 2–3 minute script. The hook (2020 goal missed) → open one country timeline → the demo finding with the PDF page → brand page showing passes and fails → the cross-country view → validation table → limits in one sentence.

---

## 11. Order of work

| Phase | Goal | Done when |
|---|---|---|
| 0 | `git init`, `.gitignore`, `requirements.txt`, PROGRESS/DECISIONS files, source manifest. Commit and push. | first push |
| 1 | Download and extract the Layer 1 reports (3–4 countries, 2+ studies each) → `data/extracted/`. Build `laws.csv`. Validation for these reports. Tests. | validation shows matches, or mismatches are logged |
| 2 | `analyze.py`: limit at purchase, before/after shares, brands above the limit after the law. Find the demo finding (section 9). | demo finding verified |
| 3 | Website sections 1, 2, 5, 6. README and DEMO.md drafts. **Commit and push. Layer 1 complete.** Target: before 13:00 Qatar time. | site opens with no errors |
| 4 | Layer 2: more reports and the cross-country view. Commit after each report. | |
| 5 | Layer 3: search, brand pages, downloads. | |
| 6 | Final pass by **18:30 Qatar time**: run tests, check every README claim against the data, check links, update PROGRESS.md, push. | clean `git status`, pushed |

At the end of every phase, update `PROGRESS.md` with what was done, what's next, anything a human must do, and the last commit hash.

---

## 12. Post-Layer-1 features

1. **Label vs Lab.** Extract paint-can claims printed in the source reports into `label_claim`, including “lead-free”, “no added lead” and label statements about lead content. List every sample with a lead-free or no-added-lead claim and a measured value above the limit in force at purchase. Show the claim, lab value, year and PDF page. Use “This label claimed X; one sample tested at Y ppm in YEAR.”
2. **Re-test radar.** For each country and brand, compute its last public test year, whether a law took effect after that test and whether its last test had a sample above the applicable limit. Rank the most overdue re-tests with a last-test exceedance and a law in force since that test, oldest first. Use “No public NGO test found since YEAR” and scope the statement to the sources checked.
3. **Optional stretch, only if all other work is done by 16:00 Qatar time.** Build “Scan a can” using Tesseract.js from `cdn.jsdelivr.net` to read a brand name from a photo in the browser and open the brand page. Show “This shows past tests of this brand, not a test of your can.”

Commit and push after each feature.
