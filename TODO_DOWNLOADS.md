# Source archive checklist

## Two original files still needed for the full audit

On 13 December 2026, 24 of 26 registered files passed the local archive checks. Both remaining studies already appear in the ledger. Their sample readings have been checked against other copies. The site builds from the committed extracts.

The original IPEN links in [SOURCES.md](SOURCES.md) were reported unavailable. The best source for these exact editions is the teammate who first extracted them. Put matching copies directly in `lead-paint-ledger/sources/` under the filenames below. Keep all PDFs out of Git.

| Study | Required filename | Evidence checked |
| --- | --- | --- |
| Philippines 2023, 33 pages | `philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf` | All 46 readings match [indexed Table 4, pp. 28–31](https://ipen.org/sites/default/files/documents/philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2.pdf#page=28). The indexed text provides no file checksum. |
| Sri Lanka 2021, 20 pages | `2021_lead_report_cej_oki_joint_study_0.pdf` | All 37 readings match the [publisher's copy](https://ejustice.lk/lead-content-of-paints-in-sri-lanka-october-2021/). Keep that copy separately as `sri-lanka-2021-cej.pdf` because its checksum differs. |

Run `python scripts/verify_release.py --available-only` to check the files on hand. Run `python scripts/verify_release.py` for the full audit once both originals are present.

## Five downloads verified on 13 December 2026

All five match the SHA-256 values and page counts in [SOURCES.md](SOURCES.md). See [verification details](VERIFY.md#source-archive-update).

| Local file in `sources/` | Pages | Check |
| --- | ---: | --- |
| `sri-lanka-2015.pdf` | 39 | 56 records |
| `database_of_ipen_country_studies_on_lead_in_paint_october_2024.pdf` | 3 | 25 reference values across five studies |
| `ipen-2021-lead-paint-esdo_v1_2aq-en_0.pdf` | 34 | 63 records |
| `bangladesh-2015leadpaint_0.pdf` | 44 | 56 records |
| `lead_paint_report_0.pdf` | 26 | 85 records |

## Older optional expansion requests

These seven historical reports are outside the 26-file audit. The original links below returned HTTP 403 during the initial review. Skip them for the current release.

- `asia-2014.pdf` - [Asia Regional Paint Report](https://ipen.org/sites/default/files/documents/Asia%20Regional%20Paint%20Report%20final.pdf)
- `philippines-2013.pdf` - [Philippine Paint Report](https://ipen.org/sites/default/files/documents/Philippine%20Paint%20Report%202013%20%28FINAL%29.pdf)
- `philippines-2015.pdf` - [Lead in New Enamel Household Paints in the Philippines](https://ipen.org/sites/default/files/documents/National%20Report%20Lead%20in%20New%20Enamel%20Household%20Paints%20in%20the%20Philippines.pdf) · [Alternate IPEN copy, 44 pages](https://ipen-china.org/sites/default/files/documents/National%20Report%20Lead%20in%20New%20Enamel%20Household%20Paints%20in%20the%20Philippines.pdf)
- `philippines-2017.pdf` - [Lead in Solvent-Based Paints for Home Use in the Philippines](https://ipen.org/sites/default/files/documents/ipen-philippines-lead-report%20final.pdf)
- `sri-lanka-2013.pdf` - [Lead in Sri Lanka’s New Enamel Household Paints](https://ipen.org/sites/default/files/documents/National%20Report%20on%20Lead%20in%20Sri%20Lanka%27s%20New%20Enamel%20Household%20Paints%20EN%20Dec.%202013.pdf)
- `nepal-2015.pdf` - [CEPHED/IPEN June 2015 report](https://ipen.org/sites/default/files/documents/National-Report-Lead-in-New-Enamel-Household-Paints-in-Nepal-2015-EN.pdf)
- `kenya-2012.pdf` - [iLima/IPEN September 2012 report](https://ipen.org/sites/default/files/documents/Lead%20in%20Kenyan%20Household%20Paint%20Sept.%202012.pdf)
