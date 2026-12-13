# Lead Paint Ledger

- **What it is:** A searchable, dated, brand-level ledger of 1,330 physical paint samples extracted from 23 NGO lab-test PDFs across seven countries, comparing each sample against the legal lead limit in force for its paint type at purchase.
- **The gap:** The UN/WHO Lead Paint Alliance aimed for lead paint laws in every country by 2020, yet WHO confirmed binding controls in only 48% of countries as of 16 January 2024—and NGO shelf tests keep finding high-lead paint even after laws take effect.
- **Headline finding:** More than three years after the Philippines’ 90 ppm ban completed phase-out (1 January 2017 for decorative paints; 1 January 2020 for all remaining categories), one yellow Sinag Paint Aerosol spray sample (`PH-36`, manufactured 7 May 2022, bought 2023, tested by SGS Forensic Laboratories) carried a “Lead Free” label yet measured **78,000 ppm** ([Philippines 2023 report, PDF p. 30](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=30); [manufacture date, p. 27](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=27)).

## Why it matters

- WHO (October 2026) estimates that lead exposure causes more than 3.5 million deaths a year worldwide ([UN News, October 2026](https://news.un.org/en/story/2026/10/1168600)).
- UNICEF and Pure Earth estimated in 2020 that about one in three children globally have blood lead levels at or above 5 µg/dL ([*The Toxic Truth*, 2020](https://www.unicef.org/reports/toxic-truth-childrens-exposure-to-lead-pollution-2020)).

## What it is

Lead Paint Ledger records dated paint samples from NGO lab reports. Each sample points to the original PDF page and is compared with the legal limit in force at purchase for its paint type where the evidence supports that comparison.

[Open the live ledger](https://rahmat9009.github.io/lead-paint-ledger/) · [Search Paints](https://rahmat9009.github.io/lead-paint-ledger/search.html) · [CSV](docs/samples.csv) · [JSON](docs/samples.json)

## After the headlines

The Lead Paint Alliance sought laws in every country by 2020. By 31 December 2020, 79 countries (41%) had confirmed binding controls. WHO reported 48% of countries with legally binding controls as of 16 January 2024. [UNEP 2020 update](https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint) · [WHO indicator](https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint)

## What we found

- **Bangladesh 2025.** ESDO lists 68 of 161 results individually, all above 90 ppm (42.2% of the study). The maximum is 190,000 ppm. The other 93 stay in the aggregate. The partial list is excluded from pooled rates and rankings. [ESDO report, pp. 56–60](https://esdo.org/wp-content/uploads/2026/10/Colors-of-Concern.pdf#page=56)
- **Indonesia 2021.** The Nexus3 solvent-based table has 78 of 101 above the 90 ppm benchmark (77.23%). The full study includes other paints and reports 88 of 120. [Nexus3 report, Table 10](https://ipen.org/sites/default/files/documents/lead_in_solvent-based_paints_in_indonesia_2021_nexus3_english.pdf#page=44)
- **Screening.** Search 175 separately attributed [Pure Earth XRF records](docs/screening.html) by workbook item ID or original description. They do not enter lab totals or comparisons.

- **Philippines.** DENR Administrative Order 2013-24 set a 90 ppm limit effective 1 January 2017 for decorative paints and 1 January 2020 for industrial and all remaining paint categories. In the 2023 study, 20 of 46 confirmed above 90 ppm; 26 unresolved (reported as `<100` or `<200`) — specifically 2 of 9 decorative, 5 of 17 industrial, 1 of 6 anticorrosive, and 12 of 14 spray paints confirmed above 90 ppm, with the remaining 26 samples censored as `<100` or `<200` ppm. Five spray samples carried “Lead Free” or “No Pb” labels while measuring 200–78,000 ppm. In 2020–2022, 85 of 100 XRF-screened imported spray paints were confirmed above 90 ppm by SGS. (Earlier reports awaiting sample extraction: 2013, 2015 and 2017. The 2023 report (p. 20) describes the 2017 decorative study as after the phase-out; those report-level figures — 61% of 122 decorative paints above 90 ppm in 2013 and 23% of 104 in 2017 — are kept out of the ledger’s sample totals.) [2023 report, pp. 25–31](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=25) · [2022 spray report, pp. 13–23](https://ipen.org/wp-content/uploads/2026/03/lead_paint_report_0.pdf#page=13)
- **Bangladesh.** Before BSTI’s mandatory 90 ppm household paint standards (`BDS 1423:2018`, `BDS 1827:2018`, `BDS 1833:2018`; [Bangladesh Gazette Extraordinary of 4 July 2018, S.R.O. No. 220-Law/2018, p. 3](https://www.dpp.gov.bd/upload_file/gazettes/26670_89189.pdf#page=3), taking effect two months after Gazette publication in September 2018; cited as SRO No. 221-Law/2018 in ESDO/IPEN 2021, p. 16), 6 of 6 Dhaka enamel samples in the 2011 study and 43 of 56 enamel samples (77%) in the 2015 study exceeded 90 ppm. In 2021, 15 of 49 decorative household samples (31%) still exceeded the binding 90 ppm limit (brands anonymised as `Brand 1`–`Brand 26`), including two decorative samples labelled “Lead Free” (22,000 ppm) and “Lead Safe Paint” (500 ppm). Fourteen additional industrial and anticorrosive samples in 2021 fall outside the household standard. [2015 report, pp. 25–29](https://ipen.org/wp-content/uploads/2026/03/bangladesh-2015leadpaint_0.pdf#page=25) · [2021 report, pp. 29–31](https://ipen.org/wp-content/uploads/2026/03/ipen-2021-lead-paint-esdo_v1_2aq-en_0.pdf#page=29)
- **Sri Lanka.** Before Gazette No. 1725/30 set a 600 ppm limit for enamel and floor paints (effective 1 January 2013), 13 of 19 enamel samples (68%) in 2009 exceeded 600 ppm. After the law, 26 of 56 enamel samples (46%) exceeded 600 ppm in 2015 (brands undisclosed; one sample unlinked). In the 2021 CEJ/OK International study (AI-transcribed from Annex 3 images and independently re-checked against the images with a second AI model (37/37 values matched)), 0 of 13 enamel samples and 0 of 4 floor paint samples exceeded 600 ppm (all 17 were below 90 ppm). Five of the 20 samples of other paint types exceeded 90 ppm. All five were lacquers or anticorrosives, and one exceeded 600 ppm. [2009 report, p. 14](https://toxicslink.org/wp-content/uploads/2022/08/Lead_in_PaintsReport_Global_Report_mail.pdf#page=14) · [2015 report, pp. 27–32](https://news.ejustice.lk/wp-content/uploads/2021/09/National-Report-Lead-in-New-Enamel-Household-Paints-in-Sri-Lanka-2015.pdf#page=27) · [2021 report, pp. 17–18](https://ipen.org/sites/default/files/documents/2021_lead_report_cej_oki_joint_study_0.pdf#page=17)
- **Nepal.** In 2010 and 2011 studies, 11 of 13 and 8 of 12 household enamel samples exceeded the later 90 ppm benchmark. After Nepal’s 90 ppm limit took effect on 20 June 2015, CEPHED found 30 of 62 household enamel samples (48%) above 90 ppm in 2021, plus 7 of 21 spray samples. [2011 report, pp. 31–33](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=31) · [2021 report, pp. 10–11](https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf#page=10)
- **India.** Across ten household enamel studies (2007–2025), pre-law shares above 90 ppm ranged from 22% (2011) to 95% (2015; 224/250 or 90% in 2013). After India’s 90 ppm rule took effect on 2 November 2017 (stock transition to 2 November 2019), 17 of 17 physical SME samples in 2019 (plus 3 lab duplicates kept visible and excluded from totals), 20 of 22 binding-eligible samples in 2020, and 43 of 46 household enamel samples in 2023 (2025 report) still exceeded 90 ppm. [2013 report, pp. 32–50](https://toxicslink.org/wp-content/uploads/2022/08/Lead-in-Paint2013.pdf#page=32) · [2019 report, p. 20](https://toxicslink.org/wp-content/uploads/2026/05/Lead_in_Paints%20in%20India%202019-6.pdf#page=20) · [2025 report, pp. 28–34](https://toxicslink.org/wp-content/uploads/2025/06/Lead%20in%20Paint%20-%20May%202025%20%281%29.pdf#page=28)
- **Across countries.** Solvent-based household paint samples from Kansai Nerolac Paints measured above 90 ppm in India (2009 CSE report) and Nepal (2011 Toxics Link–CEPHED report), with manufacturer confirmed in every sample. Four additional brand name overlaps without manufacturer confirmation in at least one country (`Brolac`, `Galaxy`, `Glory`, `Ujala`) are kept as separate country/report-scoped brand pages linked by a visible “possible match — not confirmed” note. [India, p. 27](https://cdn.cseindia.org/userfiles/lead_paints.pdf#page=27) · [Nepal, p. 32](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=32)

## What already exists and how we differ

Several public resources already track lead in paint and overlap with parts of this project:

- **IPEN’s country-studies database and map** summarize country studies (percent above 90/600/10,000 ppm, max, min, binding limit, sample count, study year), and **Our World in Data** maps country-level binding controls. Neither exposes individual sample rows or brand names. [IPEN study index](https://ipen-china.org/projects/eliminating-lead-paint/ipen-research) · [IPEN map](https://ipen-china.org/projects/eliminating-lead-paint/lead-levels-paint-around-world) · [Our World in Data](https://ourworldindata.org/lead-paint)
- **LEEP** publishes individual paint test results and repeat follow-up studies — including in Peru, Ghana, and Malawi — often using anonymised brand labels. [Peru study appendix](https://leadelimination.org/news/paint-study-in-peru#appendix) · [Ghana follow-up](https://leadelimination.org/update-on-lead-paint-in-ghana/) · [Malawi follow-up](https://leadelimination.org/news/malawi-follow-up-study)
- **Detect Lead** publishes an open, downloadable paint database covering 500 products and 599 measurements across house paint, art paint, automotive coatings, and industrial paints (drawing on Pure Earth market surveys, consumer surveillance, and recalls), with brand fields and source links. [Detect Lead paint database](https://detectlead.com/pages/lead-database-paint)
- **Pure Earth’s Rapid Market Screening (RMS)** screened thousands of consumer products including paints across 25 low- and middle-income countries (*Scientific Reports*, 2024: [doi:10.1038/s41598-024-59519-0](https://doi.org/10.1038/s41598-024-59519-0)).
- **Individual NGO reports themselves** already make multi-year comparisons and call out misleading labels — for example, EcoWaste Coalition’s 2023 Philippines report compares decorative compliance across 2013, 2017, and 2023 on [p. 20](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=20) and documents `"Lead Free"` / `"No Pb"` label claims alongside lab measurements on [pp. 30–31](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=30).

**What Lead Paint Ledger adds:** Lead Paint Ledger links individual NGO paint tests to their original PDF pages and shows which legal limit applied to each sampled can, when and where it was bought.

## Explore the ledger

[The homepage](docs/index.html) opens with the Philippine 2023 study. Each mark represents a physical sample. Select a shaded country, use the country menu or enter a country in search. Choose a report to see its own denominator, a dated paint example and a link to that study’s records. The four [news sources and follow-up links](pipeline/headlines.json) connect published headlines to the relevant tests. Examples illustrate individual tests. Open **Test details** for the lab, purchase period, original wording, applicable rules and any report-linked history. Swatches illustrate reported shade names. Colours never encode risk.

[Database](docs/database.html) keeps a brand-only filter, sample IDs, additional filters, all rows and downloads. [Timelines](docs/comparisons.html#timelines) separates coverage from the five dated legal timelines. [Brands found in multiple countries](docs/comparisons.html#cross-country) shows multi-country records. [Validation](docs/validation.html) records differences with the original reports. [Methodology](docs/methods.html) explains coverage and uncertainty. Without JavaScript the static result pages retain all rows and source links.

## How it works

We extract rows directly from the original lab-test PDFs, keeping their raw measurements and PDF page numbers. Brands are merged into one history only when both normalized brand name and normalized manufacturer are confirmed to match; unconfirmed same-name records stay on separate country/report-scoped pages linked by a visible “possible match — not confirmed” note, and anonymised brand labels (`Brand 1`, `Brand type A`) remain anonymised and unmatched. The comparison code uses paint type, purchase dates and documented phase-outs or stock transitions. Samples bought before a binding limit can be shown against the later numerical benchmark.

**Label Claims vs Results** retains the original 17 qualitative examples above a binding limit and adds 11 Indonesian label observations and 19 numeric comparisons (6 exceed, 9 within, 4 inconclusive). Measurements cannot establish intent. [Evidence CSV](data/label_vs_lab.csv)

**Product histories** link six Indian and ten Philippine products to previous results reported by the authors. An eleventh Philippine comparison has a conflicting code and is displayed separately. [History CSV](data/product_histories.csv)

**Which brands should be tested again?** is a follow-up queue limited to this collection, tracking the latest report in this ledger for **520 country and recorded-name entries**. It lists **134 recorded names** whose latest report in this ledger had a sample above the binding limit in force at purchase, ordered oldest ledger report first, separately lists **203 recorded names** above 90 ppm before a law took effect with no later report in this ledger for that recorded name, and displays related recorded name variants (such as `Sinag Paint Aerosol` / `Sinag Spray Paint` / `Sinag`) together for review. [Which brands should be tested again?](https://rahmat9009.github.io/lead-paint-ledger/retest-radar.html) · [Radar data](data/retest_radar.json)

## Validation results

The ledger extracted **1,330 physical paint samples** (plus 3 lab duplicate rows in `india-2019`, 1,333 measurement rows total) across **23 reports** (17 with named sample-level brand tables) in seven countries, generating **562 brand pages**. Every report is audited against its own stated totals (`sample count`, `count above 90 ppm`, `% above 90 ppm`, and `maximum ppm`, where published). The five reports previously matched to IPEN’s October 2024 country-studies database (`bangladesh-2021`, `india-2020`, `kenya-2017`, `philippines-2023`, `sri-lanka-2021`) are compared directly on five fields: `sample count`, `% above 90 ppm`, `% above 600 ppm`, `% above 10,000 ppm`, and `maximum ppm`. Three (`bangladesh-2021`, `philippines-2023`, `sri-lanka-2021`) match all five fields. For `india-2020`, `sample count`, `% above 90 ppm`, and `% above 600 ppm` match, while `% above 10,000 ppm` differs (ledger 19/32 = 59.4% vs IPEN 46%, IPEN database p. 2) and IPEN rounds the maximum from 186,062 ppm to 186,000 ppm; no measurement was altered. For `kenya-2017`, `sample count`, `% above 600 ppm`, `% above 10,000 ppm`, and `maximum ppm` match, while our strict extraction confirms 34/51 (66.7%) above 90 ppm vs IPEN’s 69%—one possible explanation is that our strict extraction keeps one `<200` ppm reading unresolved at 90 ppm (35/51 = 68.6% if counted above 90 ppm). All discrepancies and all 37 image-transcribed rows from `sri-lanka-2021` are documented in [VERIFY.md](VERIFY.md). [Validation CSV](data/validation.csv)

[SOURCES.md](SOURCES.md) records 26 source files including alternate layouts and contextual sources. The latest [archive check](TODO_DOWNLOADS.md) verified 24 registered files. The full audit still needs the original Philippines 2023 and Sri Lanka 2021 PDFs.

## Limits

NGOs bought the paints by convenience. Each share describes the paints sampled in that study and cannot establish a national average or a change caused by a law. Censored results retain their stated bounds, and undisclosed or anonymised brands remain undisclosed. Companies may have changed formulas since the studies.

This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing.

## How to run

```bash
python -m pip install -r requirements.txt
python -m pytest
python -m pipeline.analyze
python -m pipeline.validate
python -m pipeline.build_site
python scripts/verify_release.py --available-only
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. Try India → Spark → yellow for a report-linked history, or Indonesia → Tractor Enamel for a result exactly at the benchmark. Search filters work on the static site, including on GitHub Pages. The headline totals cover only the laboratory ledger.

For the browser suite, with Node, Playwright and a local browser available, run `node scripts/browser_check.cjs http://127.0.0.1:8000/`. On Windows it uses Edge. The optional workbook importer needs openpyxl (`python -m pip install openpyxl`) and the [Zenodo file](SOURCES.md). Run `python -m pipeline.screening tmp/pure-earth.xlsx` before building. Normal builds use the checked-in screening CSV.

The `--available-only` option reports missing originals and still checks all available files. Omit it for a full archive check. The site uses the committed extracts. `python scripts/verify_release.py` verifies all internal HTML links, confirms `docs/samples.csv` and `docs/samples.json` match `data/samples.csv`, checks that every brand page corresponds to a distinct `brand_key`, and validates all local PDF SHA-256 hashes and page bounds against `SOURCES.md` and `data/source_manifest.csv` (pass `--check-urls` to also probe external links). To reproduce extraction, download the PDF for each supported report to the filenames in [SOURCES.md](SOURCES.md), then run `python -m pipeline.extract` before analysis. You can pass individual report IDs to extract only those reports.

## Sources

[Source manifest](data/source_manifest.csv) · [PDF hashes and page counts](SOURCES.md) · [Law dates and sources](data/laws.csv) · [Downloads pending](TODO_DOWNLOADS.md)

## AI tools used

Research and idea checking used ChatGPT, Claude, Gemini and Perplexity. Codex and Google Antigravity (Gemini) assisted with code and site generation. Codex also adapted the team’s paint study, built the generated interface and tested the search and evidence paths. Codex assisted with source research, Table 2 comparisons, extraction, Indonesian image transcription, row checks, tests and documentation. Of 23 lab reports, 21 use text tables and two use images (37 Sri Lanka and 101 Indonesia rows). Review methods and limits are in [VERIFY.md](VERIFY.md). Teams should be able to explain every step.

## Components and reuse

- The inline map uses [Natural Earth 1:110m country boundaries](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/) under its [public domain terms](https://www.naturalearthdata.com/about/terms-of-use/). The crop uses the original equirectangular grid extended across Indonesia. To update the bundled map, download the [GeoJSON](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson) and run `python scripts/draw_atlas.py tmp/world.geojson`. Normal builds use the checked-in SVG.
- The Pb mark, bristles, aerosol drawing and Canvas 2D specimen use the project’s design studies. Only the active large specimen is rendered. After a palette change, run `node scripts/draw_swatches.cjs` with Playwright and Python available to regenerate the small local sprite. The normal build and public site require no external fonts, map services or image APIs.

- The site runs on plain HTML, CSS and JavaScript. Python (PSF licence) powers the build. PyMuPDF (AGPL-3.0 or commercial) and pdfplumber (MIT) read PDFs. openpyxl (MIT) is optional for the workbook. Testing used pytest (MIT), Node.js (MIT) and Playwright (Apache-2.0). The existing requirements also list pandas (BSD-3-Clause) and RapidFuzz (MIT).
- [Pure Earth data](https://zenodo.org/records/10444602) is used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with attribution, row selection and coding details in [SOURCES.md](SOURCES.md). Original NGO reports remain with their publishers. The ledger cites factual observations. No report PDFs are redistributed. AI tools are hosted services under their respective provider terms.

The team built the ledger and its extracts during the Blind Spot Hackathon (12–13 December 2026). The credited reports, studies, libraries and third-party data predate the event.
