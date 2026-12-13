# Progress

## Research navigation

The shared header exposes five primary links and four direct research links on every page. Both comparison sections keep their original anchors. Search Paints has its own active link, and brand pages and XRF screening remain under Database. The homepage and logo from `40435d9` are preserved.

## Homepage and shared design

The homepage now explains why lead in paint matters and links a 2023 Philippine finding to the five label claims and the PH-36 lab result. All pages share the revised Pb mark, neutral palette and red navigation accents. This builds on `bea55b2`. The [two outstanding source files](TODO_DOWNLOADS.md) remain unchanged.

## Search and evidence views

The static site now uses the full laboratory country list for the map, list, country menu and search suggestions. Indonesia has a benchmark comparison and a direct route to all 101 samples. Search opens the original evidence in one expansion. Research tables, comparisons, validation checks and methods have separate pages. Run the [release checks](README.md#how-to-run) after changing the generator or evidence.

## Data integration from 5b58136

The two additions are in c35d70d, historical comparisons in 4e7cf86, search and the explorer in dc374e4, separate screening in 5fdbd1b and release checks in 75e26cf. The rebuilt ledger has 1,330 physical samples, 23 reports and seven countries. Original fields and histories are preserved. Twenty tests passed.

On 13 December 2026, five more PDFs passed verification against the records at `96b0132`. The [archive check](TODO_DOWNLOADS.md) now covers 24 of 26 registered files. Re-extracting 260 records reproduced all published data. [Separate checks](VERIFY.md#source-archive-update) confirmed the measurements for the two outstanding editions.

## Previous releases

| Phase | Status | Commit |
| --- | --- | --- |
| 0 | Scaffold pushed by the team. | 55fdc86 |
| 1 | Verified three candidate PDFs, logged eight blocked ones, extracted seven reports, added laws and validation. | fb06c79 |
| 2 | Computed purchase-time comparisons for three timelines and verified the Nepal demo finding against the PDF. | 2c0da26 |
| 3 | Built the static timelines, validation and methods site. Verified the desktop and mobile pages in Edge. | 6b049bd |
| 4 | Added five reports and cross-country evidence. Total 523 samples from 12 reports across five countries. GitHub Pages built from main:/docs. | 3b0f7dc |
| 5 | Published search, 191 brand pages, and complete CSV and JSON downloads. | 3e563e7 |
| 12a | Added Label vs Lab and verified eight qualifying sample records. | b32737c |
| 12b | Published Re-test radar for 196 country and brand records. | ec2ef85 |
| 6 | Re-extracted all 12 reports and verified the release. Six tests pass, both exports agree, internal links resolve, and Pages serves the site. | 37483d0 |
| 7 | Cataloged 11 new PDFs in SOURCES.md and source_manifest.csv; filled IPEN October 2024 database validation for all 5 covered reports; extracted and validated 9 new reports (philippines-2023, bangladesh-2021, bangladesh-2015, sri-lanka-2021 [image], philippines-2022-spray, india-2013, india-2019, india-2017, india-2007). Total 1,164 samples across 21 reports in 6 countries. Updated laws.csv for PH/BD/SL scopes, fixed Re-test radar (128 overdue + 192 pre-law >90 ppm), updated timelines (5 countries), verified Philippines 2023 PH-36 demo finding, rebuilt site (429 brand pages, 18 Label vs Lab), ran all tests and link/hash audits. | 50f06eb |
| 8 | Fixed all 187 non-PDF source URLs (`philippines-2023`, `philippines-2022-spray`, `bangladesh-2015`) so every sample link ends in `.pdf#page=N` matching the extracted layout (`c41454a`); flagged the 3 `india-2019` lab duplicate rows (`TL-18`, `TL-19`, `TL-20`) as `lab_duplicate = true` so all totals, timelines, percentages, validation, and Label vs Lab count each physical paint once (1,161 physical samples, 17 for `india-2019`, 17 Label vs Lab) while keeping duplicates visible and marked `"lab duplicate"`. Audited all 21 reports for duplicates; 7 tests pass and release audit is green. | 77c9d1b |
| 9 | Applied all 13 review fixes: IPEN 600/10,000 ppm validation columns + India 2020 59.4% vs 46% log; Philippines 2017 post-phase-out wording; unresolved category in hero/timelines/tables; censored-below vs measured-at-or-below split + AGENTS.md rule 5; documented timeline periods + India CSE May 2009 + Sri Lanka 2021 two windows; search Clear filters `setTimeout(update, 0)` + JS test; conservative brand identity (460 separate brand pages with `"Possible match — not confirmed"` cross-links; Kenya Galaxy unlinked from Venus Paints); Re-test radar scoped wording + related name variants grouped without `"overdue"`; Nepal 2021 Bikram Sambat & India 2013 chronology conflict flags; Kenya anticorrosive annotations (p. 20) + Bangladesh July 4, 2018 Gazette citation; rewritten README uniqueness section; Label vs Lab claim basis + Toxic Truth citation + TODO & Sri Lanka wording; tracked `scripts/verify_release.py` audit script passing green. | current |

Human action: optionally provide the seven outstanding source requests (five recorded as HTTP 403) in `TODO_DOWNLOADS.md` (notably Philippines 2013/2015/2017). All 37 `sri-lanka-2021` rows were AI-transcribed from Annex 3 images and independently re-checked against the images with a second AI model (37/37 values matched).
