# Verification

All current extractions use the PDFs’ text layers. Opening pages and tables were checked against page renders. No rows were transcribed from images. Links use physical PDF page numbers.

| Report | Check |
| --- | --- |
| Global 2009, Sri Lanka | PDF pp. 13–14 report 45.4% over 90 ppm. The table has 15/33 (45.45%, or 45.5% to one decimal). Geography and sample count match the chapter. |
| South Asia 2011 | PDF p. 32 includes a result of exactly 90 ppm among 17 samples described as exceeding 90 ppm. The strict count is 16/27 (59.26%). Tables 3 and 4 use different serials. The extraction joins uniquely on country, brand and shade. Brand footnote markers are ignored only for the join. |
| India 2015 | PDF pp. 22–28 link sample IDs and purchase dates. Sample-level brands are undisclosed. The named identities cannot be recovered from the report’s coded group summaries. |
| India 2020 | PDF p. 12 reports 90% above 90 ppm. Table 1 and the three results below 90 ppm on p. 17 imply 29/32 (90.625%). |
| Nepal 2021 | PDF p. 23 gives a 0.01 ppm detection limit. Table 8 on pp. 42–46 uses ND for 18 observations. All retain the original text. |
| Sri Lanka 2015 | PDF p. 27 gives a purchase record for SRL-250, while Table A.2 on pp. 30–31 gives only 55 results and omits that ID. The corresponding measured result remains unknown. Table A.3 (p. 32) uses brand codes without a sample-ID key. |
| IPEN October 2024 | Verified against `sources/database_of_ipen_country_studies_on_lead_in_paint_october_2024.pdf` (3 pages; one latest study per country). For India 2020 (p. 2), IPEN lists 32 samples, 91% above 90 ppm (matches 29/32 = 90.625%), and rounds the max 186,062 ppm to 186,000 ppm. For Kenya 2017 (p. 2), IPEN lists 51 samples, 69% above 90 ppm, and 160,000 ppm max; our strict extraction confirms 34/51 (66.67%) above 90 ppm with one `<200` result unresolved at 90 ppm (matching the report table note above). Earlier studies and Nepal 2010/2021 (IPEN lists Nepal 2024, n=20) are not in the October 2024 table. |
| Kenya 2017 | Table 2 (p. 21) reports 69% above 90 ppm. Table 4 (pp. 30–32) gives 34 confirmed results above 90 ppm and one `<200` result unresolved at 90 ppm. KEN-27 is printed as `97,00` on p. 31. Its raw entry stays intact and its normalized concentration is 97,000 ppm, the value identified by sample ID on p. 19. |
| India 2025 | Tables 3–4 (pp. 28–34) contain five censored results with bounds above 90 ppm. The 46 confirmed exceedances match p. 21. IND-447's printed purchase date has surplus slashes, so the ledger uses the report’s purchase window. |
| CSE India 2009 | Annexure II (p. 27) prints `0.00` for codes 004 and 008. Page 16 identifies both as non-detects. Both retain the printed value and have blank measurement and detection-bound fields. Metadata for codes 025 and 028 was read directly from the page 26 text where its PDF rulings merge the cells. |
| Philippines 2023 | Tables 3–4 (pp. 25–31) contain 46 samples (9 decorative, 6 anticorrosive, 14 spray, 17 industrial per pp. 19–20). All 26 non-exceeding samples are reported as `<100` or `<200` ppm and stay censored (`unknown` at 90 ppm). The 20 confirmed exceedances (43.48%) and 98,000 ppm max match both the report (pp. 5, 17–18) and the IPEN October 2024 database (p. 2). Five spray samples (`PH-35`–`PH-37`, `PH-39`, `PH-41`) carried `"Lead Free"` or `"No Pb"` labels while measuring 200–78,000 ppm (pp. 30–31). |
| Bangladesh 2021 | Table 3 (pp. 29–31) contains 63 samples (49 decorative, 7 anticorrosive, 7 industrial) with brands anonymised as `Brand 1`–`Brand 26`; anonymised labels are preserved and left unmatched (`brand_key` empty). All 20 exceedances (31.75%) and the 190,000 ppm max match both the report (p. 7) and the IPEN October 2024 database (p. 1). Decorative samples `BGD-328` (500 ppm, `"Lead Safe Paint"`) and `BGD-339` (22,000 ppm, `"Lead Free"`) exceeded Bangladesh's 90 ppm household limit despite label claims (p. 30). |

The [candidate manifest](data/source_manifest.csv) identifies blocked reports with visible indexed pages. Partial page evidence does not establish complete table ranges. [Pending downloads](TODO_DOWNLOADS.md) has the original URLs.

## Label claims

- Nepal 2021, pp. 42–46, records yes/no in a column specifically titled “Lead-free”. We retain an affirmative claim when the column says yes. NPL 50’s entry on p. 45 reads “7 yr. Expiry” and supplies no lead-free claim.
- Nepal spray 2021, p. 22, says the four affirmative lead-related labels claimed no added lead. The four corresponding entries appear in Table 8 on p. 26.
- India 2018, p. 23, identifies TL-23 and TL-25 as labeled below 90 ppm. The remaining generic “Yes” flags do not supply sample-specific wording. India 2025, pp. 23–24 and 32, dates the Sun Gold results to 2023 and prints the lead-free claims.
