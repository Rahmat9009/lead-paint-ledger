"""Compare extracted totals with independently recorded summary values."""

from collections import defaultdict
from decimal import Decimal

from pipeline.common import DATA, read_csv, write_csv
from pipeline.normalize import normalize


def close_percent(value, reference):
    places = len(reference.partition(".")[2])
    # Some reports truncate or give a percentage to the nearest ten.
    return value.quantize(Decimal(1).scaleb(-places)) == Decimal(reference)


def validate(samples):
    by_report = defaultdict(list)
    for sample in samples:
        if sample.get("lab_duplicate") != "true":
            by_report[sample["report_id"]].append(sample)
    outputs = []
    for row in read_csv(DATA / "validation_reference.csv"):
        cohort = by_report[row["report_id"]]
        measured = [Decimal(s["lead_ppm"]) for s in cohort if s["lead_ppm"]]
        above = sum(s["above_90"] == "true" for s in cohort)
        measured_below = sum(s["above_90"] == "false" for s in cohort)
        censored_below = sum(s["above_90"] == "censored_below" for s in cohort)
        above_600 = sum(s["above_600"] == "true" for s in cohort)
        above_10000 = sum(s["above_10000"] == "true" for s in cohort)
        unknown = sum(s["above_90"] == "unknown" for s in cohort)
        percent = Decimal(100 * above) / len(cohort)
        percent_600 = Decimal(100 * above_600) / len(cohort)
        percent_10000 = Decimal(100 * above_10000) / len(cohort)
        maximum = max(measured, default=None)
        comparisons = {
            "n": len(cohort) != int(row["report_n"]) if row["report_n"] else False,
            "above 90": above != int(row["report_above_90"]) if row["report_above_90"] else False,
            "% above 90": not close_percent(percent, row["report_percent_above_90"]) if row["report_percent_above_90"] else False,
            "max": maximum != Decimal(row["report_max_ppm"]) if row["report_max_ppm"] else False,
        }
        partial = row["report_id"] == "bangladesh-2025"
        if partial:
            # No individual values for the remaining 93, even at higher thresholds.
            comparisons["n"] = len(cohort) != int(row["report_above_90"])
            comparisons["% above 90"] = not close_percent(
                Decimal(100 * above) / int(row["report_n"]), row["report_percent_above_90"])
        mismatches = ", ".join(field for field, differs in comparisons.items() if differs)
        ipen_fields = (
            row["ipen_n"],
            row["ipen_percent_above_90"],
            row["ipen_percent_above_600"],
            row["ipen_percent_above_10000"],
            row["ipen_max_ppm"],
        )
        ipen_status = "not in Oct 2024 DB"
        if row["report_id"] == "indonesia-2021":
            ipen_status = "not independently compared (subset)"
        if all(ipen_fields):
            ipen_diffs = [
                label for label, differs in (
                    ("n", len(cohort) != int(ipen_fields[0])),
                    ("% above 90", not close_percent(percent, ipen_fields[1])),
                    ("% above 600", not close_percent(percent_600, ipen_fields[2])),
                    ("% above 10,000", not close_percent(percent_10000, ipen_fields[3])),
                    ("max", maximum != Decimal(ipen_fields[4])),
                ) if differs
            ]
            ipen_status = f"differs ({', '.join(ipen_diffs)})" if ipen_diffs else "matches"
        outputs.append(dict(row, extracted_n=len(cohort), extracted_above_90=above,
                            extracted_measured_below_90=measured_below,
                            extracted_censored_below_90=censored_below,
                            extracted_percent_above_90="" if partial else f"{percent:.2f}",
                            extracted_above_600=above_600,
                            extracted_percent_above_600="" if partial else f"{percent_600:.2f}",
                            extracted_above_10000=above_10000,
                            extracted_percent_above_10000="" if partial else f"{percent_10000:.2f}",
                            extracted_unknown_at_90=unknown,
                            extracted_max_ppm=maximum, report_check=mismatches or "matches available fields",
                            ipen_check=ipen_status))
    return outputs


if __name__ == "__main__":
    rows = validate(normalize())
    write_csv(DATA / "validation.csv", list(rows[0]), rows)
