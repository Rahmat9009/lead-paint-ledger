# Lead Paint Ledger

**[Open the live ledger](https://rahmat9009.github.io/lead-paint-ledger/)**

## What it is

Lead Paint Ledger is a searchable, dated, brand-level record of **1,330 physical paint samples** from **23 NGO lab reports across 7 countries**.

You’re at a paint shop. You turn a can around and it says “Lead Free.” Most of us would probably take the label’s word for it. We wanted to know what the lab found.

In Bangladesh, a [yellow household paint sample](https://rahmat9009.github.io/lead-paint-ledger/search.html?sample=bangladesh-2021%3ABGD-339) labelled “Lead Free” measured **22,000 parts per million (ppm)** in a 2021 study. In the Philippines, a [yellow spray paint](https://rahmat9009.github.io/lead-paint-ledger/search.html?sample=philippines-2023%3APH-36) with the same claim measured **78,000 ppm** in 2023. The legal limit for both samples was **90 ppm**.[^bangladesh][^philippines]

Look up a brand and you can see which shade was tested, when it was bought and whether it was tested again. Each result takes you to the original report page and, where we could verify it, the legal limit that applied at purchase.

## Why it matters

A toddler drops a toy, picks it up and puts it back in their mouth. If the paint on a nearby window frame contains lead, the dust it sheds as the window opens and closes can end up on that toy. Children can swallow the dust or loose flakes of paint. They can also breathe the dust in.[^dust]

There’s **no known safe level of lead in a child’s blood**. Even when a child shows no obvious symptoms, lead can permanently affect brain development. It can make it harder to concentrate, learn and finish school. Exposure also increases the risk of kidney and heart disease later in life.[^who][^children]

These estimates cover **lead exposure from all sources**, including paint.

- In 2020, UNICEF and Pure Earth estimated that **1 in 3 children** had blood lead levels of at least 5 µg/dL.[^children]
- The Institute for Health Metrics and Evaluation attributed **over 3.5 million deaths** worldwide in 2023 to lead exposure, mostly through cardiovascular disease.[^who]
- A 2025 study estimated **US$305–499 billion** in lost lifetime earnings across 121 low- and middle-income countries, just for the children who turned five in a single year.[^earnings]

## After the headlines

The Lead Paint Alliance set out to get lead paint laws in place in every country by 2020. By the end of that year, **79 countries (41%)** had confirmed legally binding controls. By 16 January 2024, the share had reached **48%**.[^laws]

So what was actually on the shelves?

- **India, 2013.** *The Indian Express* reported that 90% of the house paints tested exceeded the benchmark. The sample table gives **224 of 250** above 90 ppm.[^india-news]
- **Kenya, 2017.** CEJAD and IPEN reported **35 of 51** above 90 ppm. We could confirm 34. One result was recorded as `<200 ppm`. That leaves room for a reading on either side of 90.[^kenya]
- **Indonesia, 2021.** Nexus3 reported **88 of 120** paints above 90 ppm. What if you were looking specifically for solvent-based household paints? **78 of 101** were above it.[^indonesia]
- **Philippines, 2023.** EcoWaste Coalition reported **20 of 46** above the legal limit. Five of the spray paints above it carried “Lead Free” or “No Pb” claims.[^philippines-news]
- **Bangladesh, 2025.** *bdnews24.com* reported **68 of 161** above 90 ppm. The report published individual results for those 68 paints. The other 93 appear only in the totals.[^bangladesh-news]

**What happened when someone tested the same brand a few years later?**

Take [Spark yellow in India](https://rahmat9009.github.io/lead-paint-ledger/search.html?country=India&brand=Spark&colour=yellow). Toxics Link compared a **118,417 ppm** result from 2020 with a **53,000 ppm** result from 2023. The second reading was less than half the first, and still nearly 590 times the 90 ppm limit. The authors grouped the shades “G. Yellow” and “yellow” together. We kept both names so you can see exactly what they compared.[^spark]

## Explore the ledger

- **[Find a paint](https://rahmat9009.github.io/lead-paint-ledger/search.html).** Try `Ftalit` for one brand or `Indonesia` for all 101 samples. Open **Test details** for the purchase period, lab and evidence. The colour swatches illustrate the reported shades.
- **[Explore the map](https://rahmat9009.github.io/lead-paint-ledger/#countries).** Choose Nepal and switch between the two 2021 studies. Open either study to see which paints went into its count.
- **[Check a label](https://rahmat9009.github.io/lead-paint-ledger/label-vs-lab.html?q=PH-36).** Start with `PH-36` to see the words on the can beside the reading. Open **Details** for the lab, law and any manufacturer information the report provides.
- **[Follow a country over time](https://rahmat9009.github.io/lead-paint-ledger/comparisons.html#timelines)** or [look for brands in multiple countries](https://rahmat9009.github.io/lead-paint-ledger/comparisons.html#cross-country). Check which matches have a confirmed manufacturer.
- **[See which brands could use another test](https://rahmat9009.github.io/lead-paint-ledger/retest-radar.html).** The oldest results come first. Jump to [product histories](https://rahmat9009.github.io/lead-paint-ledger/retest-radar.html#histories) for repeat tests.
- **[Browse the database](https://rahmat9009.github.io/lead-paint-ledger/database.html)** or download the full [CSV](https://rahmat9009.github.io/lead-paint-ledger/samples.csv) or [JSON](https://rahmat9009.github.io/lead-paint-ledger/samples.json). You can still read every row and follow the sources with JavaScript turned off.

## Who’s it for?

- **Journalists** can trace a headline back to the lab results and see whether anyone tested the paint again.
- **Procurement officers at schools and hospitals** can look up the paint a supplier recommends and ask for a recent lab report.
- **NGOs** can find older results above the legal limit and plan follow-up tests.
- **Customs officers and regulators** can use past results to decide which products to inspect or test next.

**Buying paint for your home?** [Search by brand and country](https://rahmat9009.github.io/lead-paint-ledger/search.html) to see when a shade was tested and how much lead the lab found. Past results can’t tell you whether the can in your hand is safe.

## What already exists and how we differ

There’s a lot of good work on lead paint. Which resource you reach for depends on what you’re trying to find out.

| If you want to know… | A good place to start |
| --- | --- |
| Which countries have lead paint laws? | [Our World in Data](https://ourworldindata.org/lead-paint) maps legal controls around the world. |
| How many samples exceeded a given level in a country study? | [IPEN](https://ipen-china.org/projects/eliminating-lead-paint/ipen-research) summarises study sizes, lead levels and the shares above 90, 600 and 10,000 ppm. |
| Have researchers gone back and tested paints again? | The Lead Exposure Elimination Project (LEEP) publishes [individual results in Peru](https://leadelimination.org/paint-study-in-peru/#appendix) and follow-up results for [Ghana](https://leadelimination.org/news/2025-in-review-advancing-lead-elimination-at-scale) and [Malawi](https://leadelimination.org/news/malawi-follow-up-study). Some reports use codes such as “Brand C”. |
| Where else have products been tested for lead? | [Detect Lead](https://detectlead.com/pages/lead-database-paint) lists 599 measurements for 500 paint products. [Pure Earth](https://www.nature.com/articles/s41598-024-59519-0) screened 5,007 consumer products across 25 countries. |
| **Did this paint match its label and meet the law at the time?** | **[Lead Paint Ledger](https://rahmat9009.github.io/lead-paint-ledger/search.html)** brings the sample, label, purchase date, applicable rule and original page together. You can follow a product across reports when the evidence supports a match. |

To find the Spark comparison, you could track down **page 24 of a 2025 report** about tests from **2023**. Or you could type [Spark](https://rahmat9009.github.io/lead-paint-ledger/search.html?brand=Spark) and open **Test details**.[^spark]

## The case for testing again

Say you have enough money to test ten cans of paint. **Which ten would you buy?**

We’d start with the [134 entries on the Ledger’s retest list](https://rahmat9009.github.io/lead-paint-ledger/retest-radar.html#shortlist). For each brand and country on that list, the latest study we found had at least one sample above the legal limit. A local team could use the original report to look for a newer batch of the same paint in the same shade.

Two examples from outside the Ledger show what can happen when researchers share the results with manufacturers and go back to the shops.

- **Ghana.** In 2023, 6 of 59 samples exceeded 90 ppm. Two manufacturers made four of those paints. After seeing the results, both told LEEP they’d switched to lead-free formulas.[^ghana] In its 2025 review, LEEP reported that lead paint’s estimated market share in Ghana had fallen by **more than half**.[^leep-review]
- **Malawi.** LEEP helped manufacturers find lead-free pigments. A red paint sample from “Brand C” measured **17,000 ppm in 2021**. When LEEP and the Malawi Bureau of Standards tested red paint from that brand again in 2023, the lab reported **below 60 ppm**.[^malawi]

The benefit can reach well beyond those ten cans. Replacing a lead pigment can reduce the lead in every batch made with the new formula. A public record of repeat tests gives manufacturers a way to show progress and regulators a way to see which paints still need attention.

## What we found

Each fraction describes the paints tested in one study. The mix of brands and paint types changes from study to study.

### Before and after a law took effect

- **Bangladesh.** All 6 Dhaka enamels in 2011 and 43 of 56 enamels (77%) in 2015 exceeded 90 ppm. The household standard took effect in September 2018. In 2021, **15 of 49** decorative paints (31%) exceeded it, including a “Lead Free” sample at 22,000 ppm and a “Lead Safe Paint” sample at 500 ppm. The report used codes from `Brand 1` to `Brand 26`. Another 14 industrial and anticorrosive paints fell outside the household standard.[^bangladesh]
- **India.** Across 10 household enamel studies from 2007 to 2025, the pre-law share above 90 ppm ranged from 22% in 2011 to 95% in 2015. The rule took effect on 2 November 2017, with a transition for existing stock until 2 November 2019. Tests found lead above 90 ppm in **17 of 17** samples from small and medium-sized producers in 2019, **20 of 22** samples covered by the rule in 2020 and **43 of 46** household enamels tested in 2023 and reported in 2025.[^india]
- **Nepal.** Before the 90 ppm limit took effect on 20 June 2015, **11 of 13** household enamel samples in 2010 and **8 of 12** in 2011 exceeded that level. In 2021, two separate studies found **30 of 62** household enamels (48%) and **7 of 21** spray paints above the limit.[^nepal]
- **Philippines.** The 90 ppm limit took effect for decorative paints on 1 January 2017 and all remaining categories on 1 January 2020. The 20 confirmed results above the limit in 2023 included **2 of 9** decorative, **5 of 17** industrial, **1 of 6** anticorrosive and **12 of 14** spray paints. The other 26 readings were below 100 or 200 ppm, so we can’t tell where they fell relative to 90 ppm. The five spray samples with lead-free claims measured **200–78,000 ppm**.[^philippines]
- **Sri Lanka.** The 600 ppm limit for enamel and floor paint took effect on 1 January 2013. The share of enamel samples above 600 ppm went from **13 of 19** (68%) in 2009 to **26 of 56** (46%) in 2015 and **0 of 13** in 2021. All 13 enamels and 4 floor paints tested in 2021 were below 90 ppm. Among 20 other paints, 5 lacquers or anticorrosives exceeded 90 ppm and one exceeded 600 ppm.[^sri-lanka]

### Which results can we compare?

- **Bangladesh.** The 2025 study found 42.2% above 90 ppm, with a maximum of **190,000 ppm**. We exclude the partial list of 68 from pooled rates and brand rankings.[^bangladesh-news]
- **Indonesia.** We show all 101 solvent-based household paints, 77.23% of which exceeded 90 ppm. We use 90 ppm as a benchmark because we couldn’t verify a binding limit for these samples.[^indonesia]
- **Across countries.** Reports identified Kansai Nerolac Paints as the manufacturer of household paints above 90 ppm in India in 2009 and Nepal in 2011. We also found the names Brolac, Galaxy, Glory and Ujala in more than one country. Without enough manufacturer evidence, we flag those as possible matches and keep their records separate.[^cross]
- **Screening and lab tests.** In a separate Philippine study, a lab confirmed **85 of 100** imported spray paints screened in 2020–2022 were above 90 ppm. Only the 85 lab results enter the Ledger. We keep [175 Pure Earth XRF screening records](https://rahmat9009.github.io/lead-paint-ledger/screening.html) separate from all lab totals and comparisons.[^screening]

## How it works

**Did the paint exceed the legal limit?** We check where and when someone bought the paint, what kind it was and whether a rule covered it. We account for phase-outs and time allowed to sell older stock. A sample bought before a law took effect can still be compared with the later benchmark.

**Did it exceed what the label promised?** That’s a separate question. In India, the label on [sample TL-22](https://rahmat9009.github.io/lead-paint-ledger/label-vs-lab.html?q=TL-22) promised no more than 90 ppm. The lab measured 240 ppm.

We found [47 label records](data/label_vs_lab.csv). Of the 19 with numerical claims, 6 exceeded the stated limit, 9 were within it and 4 were inconclusive. The other 28 include 17 samples above a legal limit and 11 Indonesian observations. We keep wording like “No added lead” as written. A lab result alone can’t tell us what someone intended to add.

**Was it the same brand?** We check both the brand and manufacturer before joining brand histories. If the report says “Brand 7,” so do we. The reports themselves link [6 Indian and 10 Philippine products](data/product_histories.csv) to earlier results. One more Philippine comparison has conflicting sample codes, so we show it separately.

**Which brands could use another test?** We checked the latest available results for [520 combinations of country and recorded name](data/retest_radar.json). For **134**, at least one sample exceeded the legal limit at purchase. We list **203** others separately because a sample exceeded 90 ppm before a law took effect and we have no later report for that name. Tests outside this collection may exist.

## Methodology

1. **Read the original tables.** We extracted text from 21 reports and transcribed image tables from 2. We kept the printed readings, sample IDs, dates and PDF pages. When the lab year was missing, we labelled the study year separately.
2. **Check the image transcriptions.** Codex helped extract and check rows. A second AI model checked Sri Lanka’s 37 readings against the images and all 37 matched. For Indonesia, Codex made a second pass over its own 101 entries against the sample roster and fresh images of the results table.
3. **Count each sample once.** Three lab repeats from India are visible but excluded from the 1,330 physical samples. We keep readings such as `<200 ppm` as reported and mark them inconclusive at 90 ppm.
4. **Compare our counts with the reports.** We checked published totals, percentages and maximum readings where available. In [one worked example](https://rahmat9009.github.io/lead-paint-ledger/validation.html#check-south-asia-2011), a report included a reading of exactly 90 ppm among 17 results above 90. We counted 16.

[Read the methodology](https://rahmat9009.github.io/lead-paint-ledger/methods.html) · [Check the results report by report](https://rahmat9009.github.io/lead-paint-ledger/validation.html) · [Review the extraction notes](VERIFY.md)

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

## AI tools used

Research and idea checking used ChatGPT, Claude, Gemini and Perplexity. Codex and Google Antigravity (Gemini) assisted with code and site generation. Codex also adapted the team’s paint study, built the generated interface and tested the search and evidence paths. Codex assisted with source research, Table 2 comparisons, extraction, Indonesian image transcription, row checks, tests and documentation. Of 23 lab reports, 21 use text tables and two use images (37 Sri Lanka and 101 Indonesia rows). Review methods and limits are in [VERIFY.md](VERIFY.md). Teams should be able to explain every step.

## Components and reuse

- The inline map uses [Natural Earth 1:110m country boundaries](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/) under its [public domain terms](https://www.naturalearthdata.com/about/terms-of-use/). The crop uses the original equirectangular grid extended across Indonesia. To update the bundled map, download the [GeoJSON](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson) and run `python scripts/draw_atlas.py tmp/world.geojson`. Normal builds use the checked-in SVG.
- The Pb mark, bristles, aerosol drawing and Canvas 2D specimen use the project’s design studies. Only the active large specimen is rendered. After a palette change, run `node scripts/draw_swatches.cjs` with Playwright and Python available to regenerate the small local sprite. The normal build and public site require no external fonts, map services or image APIs.

- The site runs on plain HTML, CSS and JavaScript. Python (PSF licence) powers the build. PyMuPDF (AGPL-3.0 or commercial) and pdfplumber (MIT) read PDFs. openpyxl (MIT) is optional for the workbook. Testing used pytest (MIT), Node.js (MIT) and Playwright (Apache-2.0). The existing requirements also list pandas (BSD-3-Clause) and RapidFuzz (MIT).
- [Pure Earth data](https://zenodo.org/records/10444602) is used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with attribution, row selection and coding details in [SOURCES.md](SOURCES.md). Original NGO reports remain with their publishers. The ledger cites factual observations. No report PDFs are redistributed. AI tools are hosted services under their respective provider terms.

The team built the ledger and its extracts during the Blind Spot Hackathon (12–13 December 2026). The credited reports, studies, libraries and third-party data predate the event.

## Sources

[All study reports](data/source_manifest.csv) · [PDF hashes and page counts](SOURCES.md) · [Law dates and sources](data/laws.csv) · [News and press releases](pipeline/headlines.json) · [Archive status and alternative copies](TODO_DOWNLOADS.md)

[^bangladesh]: Bangladesh · [2011 regional study, pp. 31–33](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=31), [2015 report, pp. 25–29](https://ipen.org/wp-content/uploads/2026/03/bangladesh-2015leadpaint_0.pdf#page=25) and [2021 report, pp. 29–31](https://ipen.org/wp-content/uploads/2026/03/ipen-2021-lead-paint-esdo_v1_2aq-en_0.pdf#page=29). See BGD-328 and BGD-339 on p. 30. The [Gazette, p. 3](https://www.dpp.gov.bd/upload_file/gazettes/26670_89189.pdf#page=3) lists S.R.O. 220-Law/2018 for standards BDS 1423, 1827 and 1833. The 2021 report cites 221 on p. 16.
[^philippines]: Philippines · EcoWaste Coalition and IPEN, [2023 results, pp. 25–31](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=25). SGS Forensic Laboratories measured 78,000 ppm in yellow Sinag Paint Aerosol [PH-36 on p. 30](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=30), manufactured [7 May 2022, p. 27](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=27). [Page 20](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf#page=20) reports 61% of 122 decorative samples above 90 ppm in 2013 and 23% of 104 in 2017. The 2013, 2015 and 2017 reports don’t enter our sample totals.
[^dust]: CDC, [About Lead in Paint](https://www.cdc.gov/lead-prevention/prevention/paint.html).
[^who]: WHO, [Lead poisoning](https://www.who.int/news-room/fact-sheets/detail/lead-poisoning-and-health), including the 2023 global mortality estimate.
[^children]: UNICEF and Pure Earth, [The Toxic Truth](https://www.unicef.org/reports/toxic-truth-childrens-exposure-to-lead-pollution-2020), 2020.
[^earnings]: [Lead-attributable productivity losses in low- and middle-income countries](https://pubmed.ncbi.nlm.nih.gov/40605844/), 2025. The estimates use 2019 US dollars. The range reflects different ways of valuing future earnings today.
[^laws]: WHO, [Lead Paint Alliance’s 2020 goal](https://www.who.int/news-room/events/detail/2019/10/25/default-calendar/international-lead-poisoning-prevention-week-2019---ban-lead-paint). UNEP, [December 2020 update](https://saicmknowledge.org/sites/default/files/meterial/GS-2020.pdf#page=2). WHO, [legally binding controls as of 16 January 2024](https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint/).
[^india-news]: *The Indian Express*, [house paint study](https://indianexpress.com/article/cities/delhi/lead-concentration-in-90-per-cent-of-house-paints-cross-acceptable-standards-study/), 20 November 2013. [Toxics Link, pp. 32–50](https://toxicslink.org/wp-content/uploads/2022/08/Lead-in-Paint2013.pdf#page=32).
[^kenya]: CEJAD and IPEN, [Kenya study summary](https://cejadkenya.org/index.php/resources/report/lead-solvent-based-paints-home-use-kenya), 2017. Compare the [published count on p. 21](https://cejadkenya.org/sites/default/files/2025-09/cejad-lead-paint-kenya-v1_4-en.pdf#page=21) with the [readings on pp. 30–32](https://cejadkenya.org/sites/default/files/2025-09/cejad-lead-paint-kenya-v1_4-en.pdf#page=30).
[^indonesia]: Nexus3 Foundation, [press release](https://www.nexus3foundation.org/press-release-study-finds-high-lead-levels-solvent-based-paints-sold-for-home-use-in-indonesia/), 27 October 2021. [Table 10, pp. 44–48](https://ipen.org/sites/default/files/documents/lead_in_solvent-based_paints_in_indonesia_2021_nexus3_english.pdf#page=44).
[^philippines-news]: EcoWaste Coalition via Pressenza, [monitoring paints sold in the Philippines](https://www.pressenza.com/2023/10/despite-progress-made-study-finds-some-leaded-paints-still-sold-in-the-philippine-market/), 21 October 2023. [Five label comparisons](https://rahmat9009.github.io/lead-paint-ledger/label-vs-lab.html?q=philippines-2023).
[^bangladesh-news]: *bdnews24.com*, [Bangladesh paint survey](https://bdnews24.com/bangladesh/ea7ba66bd167), 29 October 2025. ESDO, [Colors of Concern, pp. 56–60](https://esdo.org/wp-content/uploads/2026/10/Colors-of-Concern.pdf#page=56).
[^spark]: Toxics Link, [product comparisons, Table 2, p. 24](https://toxicslink.org/wp-content/uploads/2025/06/Lead%20in%20Paint%20-%20May%202025%20%281%29.pdf#page=24). See [TL-30, p. 15](https://toxicslink.org/wp-content/uploads/2022/08/How%20safe%20is%20your%20paint.pdf#page=15) and [IND-434, p. 33](https://toxicslink.org/wp-content/uploads/2025/06/Lead%20in%20Paint%20-%20May%202025%20%281%29.pdf#page=33).
[^ghana]: Lead Exposure Elimination Project, [Update on lead paint in Ghana](https://leadelimination.org/news/update-on-lead-paint-in-ghana), 1 July 2024. The team bought the samples in Accra and Kumasi in April 2023.
[^leep-review]: LEEP, [2025 in Review](https://leadelimination.org/news/2025-in-review-advancing-lead-elimination-at-scale). The Ghana follow-up estimated how much of the market lead paint accounted for. The 2023 figure of 6 in 59 describes only the samples tested.
[^malawi]: LEEP and the Malawi Bureau of Standards, [Malawi follow-up study results](https://leadelimination.org/news/malawi-follow-up-study), 14 December 2023. See the red “Brand C” samples in the appendix. The lab’s reporting limit was 60 ppm.
[^india]: India · Toxics Link, [2019, p. 20](https://toxicslink.org/wp-content/uploads/2026/05/Lead_in_Paints%20in%20India%202019-6.pdf#page=20), [2020, pp. 13–15](https://toxicslink.org/wp-content/uploads/2022/08/How%20safe%20is%20your%20paint.pdf#page=13) and [2025, pp. 28–34](https://toxicslink.org/wp-content/uploads/2025/06/Lead%20in%20Paint%20-%20May%202025%20%281%29.pdf#page=28). [All 10 studies](https://rahmat9009.github.io/lead-paint-ledger/comparisons.html#india).
[^nepal]: Nepal · [2010, p. 19](https://elibrary.nhrc.gov.np/bitstream/20.500.14356/709/1/680_Study%20of%20Lead%20in%20Paint%20in%20Nepal%202010.pdf#page=19), [2011, pp. 31–33](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=31) and CEPHED’s two 2021 reports on [household paint, pp. 10–11](https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf#page=10) and [spray paint, p. 26](https://cephed.org.np/wp-content/uploads/2021/10/Study-of-Lead-in-Spray-Paints-Nepal-PRINT-File-NEW-file.pdf#page=26).
[^sri-lanka]: Sri Lanka · [2009, p. 14](https://toxicslink.org/wp-content/uploads/2022/08/Lead_in_PaintsReport_Global_Report_mail.pdf#page=14), [2015, pp. 27–32](https://news.ejustice.lk/wp-content/uploads/2021/09/National-Report-Lead-in-New-Enamel-Household-Paints-in-Sri-Lanka-2015.pdf#page=27) and [2021, pp. 17–18](https://ipen.org/sites/default/files/documents/2021_lead_report_cej_oki_joint_study_0.pdf#page=17). The 2015 report withheld brand names. Its results table omits sample SRL-250, so that reading remains unknown.
[^cross]: Kansai Nerolac Paints · [India, 2009, p. 27](https://cdn.cseindia.org/userfiles/lead_paints.pdf#page=27) and [Nepal, 2011, p. 32](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=32).
[^screening]: EcoWaste Coalition and IPEN, [imported spray paints, pp. 13–23](https://ipen.org/wp-content/uploads/2026/03/lead_paint_report_0.pdf#page=13). Pure Earth, [Rapid Market Screening dataset](https://zenodo.org/records/10444602).
