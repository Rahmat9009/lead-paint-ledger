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
        unknown = sum(s["above_90"] == "unknown" for s in cohort)
        percent = Decimal(100 * above) / len(cohort)
        maximum = max(measured, default=None)
        comparisons = {
            "n": len(cohort) != int(row["report_n"]) if row["report_n"] else False,
            "above 90": above != int(row["report_above_90"]) if row["report_above_90"] else False,
            "% above 90": not close_percent(percent, row["report_percent_above_90"]) if row["report_percent_above_90"] else False,
            "max": maximum != Decimal(row["report_max_ppm"]) if row["report_max_ppm"] else False,
        }
        mismatches = ", ".join(field for field, differs in comparisons.items() if differs)
        ipen_fields = (row["ipen_n"], row["ipen_percent_above_90"], row["ipen_max_ppm"])
        ipen_status = "not in Oct 2024 DB"
        if all(ipen_fields):
            ipen_diffs = [
                label for label, differs in (
                    ("n", len(cohort) != int(ipen_fields[0])),
                    ("% above 90", not close_percent(percent, ipen_fields[1])),
                    ("max", maximum != Decimal(ipen_fields[2])),
                ) if differs
            ]
            ipen_status = f"differs ({', '.join(ipen_diffs)})" if ipen_diffs else "matches"
        outputs.append(dict(row, extracted_n=len(cohort), extracted_above_90=above,
                            extracted_percent_above_90=f"{percent:.2f}", extracted_unknown_at_90=unknown,
                            extracted_max_ppm=maximum, report_check=mismatches or "matches available fields",
                            ipen_check=ipen_status))
    return outputs


if __name__ == "__main__":
    rows = validate(normalize())
    write_csv(DATA / "validation.csv", list(rows[0]), rows)
