# Lead Paint Ledger

Nepal’s 90 ppm limit took effect on 20 June 2015. In July–August 2021, CEPHED found 30 of 62 solvent-based paint samples above 90 ppm. One golden yellow SMART sample bought in Bhardaha, Saptari, Nepal, and tested by Nepal Environmental and Scientific Services (NESS), measured 22,850.17 ppm. See [sample NPL 2 on PDF page 43](https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf#page=43) and the [study summary on PDF pages 10–11](https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf#page=10).

## What it is

Lead Paint Ledger records dated paint samples from NGO lab reports. Each sample points to the original PDF page and is compared with the legal limit in force at purchase where the evidence supports that comparison.

[Open the live ledger](https://rahmat9009.github.io/lead-paint-ledger/) · [Search samples](https://rahmat9009.github.io/lead-paint-ledger/search.html) · [CSV](docs/samples.csv) · [JSON](docs/samples.json)

## After the headlines

The Lead Paint Alliance sought laws in every country by 2020. By 31 December 2020, 79 countries (41%) had confirmed binding controls. WHO reported 48% of countries with legally binding controls as of 16 January 2024. [UNEP 2020 update](https://www.unep.org/resources/report/2020-update-global-status-legal-limits-lead-paint) · [WHO indicator](https://www.who.int/data/gho/data/themes/topics/indicator-groups/legally-binding-controls-on-lead-paint)

## What we found

- **Nepal.** In the 2011 report, 8 of 12 Kathmandu samples bought in 2010 were above the later 90 ppm benchmark. CEPHED found 30 of 62 samples above the binding 90 ppm limit in 2021. [2011 report, pp. 31–33](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=31) · [2021 report, pp. 10–11](https://cephed.org.np/wp-content/uploads/2021/10/Compliance-Monitoring-of-Lead-Paint-Standard-in-Nepal-Print-FIle-NEW-FILE.pdf#page=10)
- **India.** In the 2015 report, 96 of 101 samples were above the later 90 ppm benchmark. In the 2020 report, 29 of 32 exceeded 90 ppm numerically. We could apply the binding limit to 22 of those samples during the stock transition. Of those 22, 20 exceeded it. [2015 report, pp. 26–28](https://toxicslink.org/wp-content/uploads/2022/08/Lead-in-Paint-Report-2015.pdf#page=26) · [2020 report, pp. 13–15](https://toxicslink.org/wp-content/uploads/2022/08/How%20safe%20is%20your%20paint.pdf#page=13) · [Gazette, pp. 2–3](https://eparlib.sansad.in/bitstream/123456789/992365/1/AU2604.pdf#page=2)
- **Sri Lanka.** In the 2009 report, 13 of 19 enamel samples exceeded the later 600 ppm benchmark. In the 2015 report, 26 of 56 sampled paints exceeded the binding 600 ppm limit. One lab result could not be linked to its sample ID. The follow-up did not disclose brand names for the sample results. [2009 report, p. 14](https://toxicslink.org/wp-content/uploads/2022/08/Lead_in_PaintsReport_Global_Report_mail.pdf#page=14) · [2015 report, pp. 27–32](https://news.ejustice.lk/wp-content/uploads/2021/09/National-Report-Lead-in-New-Enamel-Household-Paints-in-Sri-Lanka-2015.pdf#page=27)

- **Across countries.** Solvent-based household paint samples from Kansai Nerolac Paints measured above 90 ppm in India in the 2009 CSE report and in Nepal in the 2011 Toxics Link–CEPHED report. The comparison uses the same numerical benchmark in both places. [India, p. 27](https://cdn.cseindia.org/userfiles/lead_paints.pdf#page=27) · [Nepal, p. 32](https://toxicslink.org/wp-content/uploads/2022/08/Double_Standard_Lead_Paint_29_June_2011.pdf#page=32)

## What already exists and how we differ

- IPEN’s country-studies database and map summarize country studies. Our World in Data’s map tracks country-level binding controls. [IPEN study index](https://ipen-china.org/projects/eliminating-lead-paint/ipen-research) · [IPEN map](https://ipen-china.org/projects/eliminating-lead-paint/lead-levels-paint-around-world) · [Our World in Data](https://ourworldindata.org/lead-paint)
- LEEP publishes individual paint results and often uses anonymous brand labels, including in Ghana and Peru. [Ghana follow-up](https://leadelimination.org/update-on-lead-paint-in-ghana/) · [Peru study appendix](https://leadelimination.org/news/paint-study-in-peru#appendix)
- Detect Lead publishes an open, downloadable paint category with 599 measurements across house paint, art paint, automotive coatings and industrial paints. Its sources include Pure Earth market surveys and consumer product surveillance and recalls. Its paint table includes a brand field and original source links. Lead Paint Ledger focuses on repeat NGO paint studies with brand identities where disclosed, explicit purchase windows and the applicable historical legal limit. [Detect Lead paint database](https://detectlead.com/pages/lead-database-paint)

## How it works

We extract rows directly from the original lab-test PDFs, keeping their raw measurements and PDF page numbers. A normalized brand name must match, and separately reported manufacturers must agree. The comparison code uses paint type, dates and documented transitions. Samples bought before a binding limit can be shown against the later numerical benchmark.

Label vs Lab lists eight samples whose reports document a lead-free or no-added-lead claim and a measurement above the binding limit at purchase. The claim and lab result link to their source pages. [Label vs Lab](https://rahmat9009.github.io/lead-paint-ledger/label-vs-lab.html) · [Evidence CSV](data/label_vs_lab.csv)

Re-test radar shows the latest test year found for 196 country and brand records. None met both conditions for the overdue ranking. Forty-four had at least one result above a numerical limit introduced after their latest test. [Re-test radar](https://rahmat9009.github.io/lead-paint-ledger/retest-radar.html) · [Radar data](data/retest_radar.json)

## Validation results

The ledger extracted 523 samples across 12 reports, including 10 with named sample-level tables. The report audit records differences, including the exact-90 boundary in the 2011 dataset and an unresolved result below a reporting limit in the Kenya study. IPEN’s October 2024 database returned HTTP 403, so its comparison is UNVERIFIED. [Validation CSV](data/validation.csv) · [Verification notes](VERIFY.md)

Of the 11 original candidate reports, three PDFs were downloaded and fully checked for sample tables. Eight returned HTTP 403. The manifest identifies the table pages visible in indexed copies, when available, and flags incomplete ranges. [Candidate manifest](data/source_manifest.csv) · [Pending downloads](TODO_DOWNLOADS.md)

## Limits

NGOs bought the paints by convenience. Each share describes the paints sampled in that study and cannot establish a national average or a change caused by a law. Censored results retain their stated bounds, and undisclosed brands remain undisclosed. Companies may have changed formulas since the studies.

This tool does not tell you whether paint in your home is safe. Old paint can only be checked by testing.

## How to run

```bash
python -m pip install -r requirements.txt
python -m pytest
python -m pipeline.analyze
python -m pipeline.validate
python -m pipeline.build_site
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. The site uses the committed extracts. To reproduce extraction, download the PDF for each supported report to the filenames in [SOURCES.md](SOURCES.md), then run `python -m pipeline.extract` before analysis. You can pass individual report IDs to extract only those reports.

## Sources

[Source manifest](data/source_manifest.csv) · [PDF hashes and page counts](SOURCES.md) · [Law dates and sources](data/laws.csv) · [Downloads pending](TODO_DOWNLOADS.md)

## AI tools used

Research and idea checking used ChatGPT, Claude, Gemini and Perplexity. Codex wrote the pipeline and website and assisted with source verification. The published rows were extracted from PDF text layers. Any later AI image transcriptions must be identified in [VERIFY.md](VERIFY.md).

All code and data in this repo were created during the Blind Spot Hackathon (12–13 December 2026).
