"""Normalize measurements and conservative brand identities from the raw extracts."""

from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
import re
import unicodedata

from pipeline.common import DATA, EXTRACTED, read_csv, write_csv

SAMPLE_FIELDS = (
    "sample_id report_id country study_year purchase_raw purchase_period purchase_start purchase_end city ngo lab "
    "paint_type paint_type_raw brand_raw brand_key manufacturer_raw manufacturer_key colour lead_ppm_raw lead_ppm censored "
    "censor_limit_ppm label_claim label_source_url test_year manufacture_raw manufacture_date date_note limit_in_force_ppm report_stated_limit_ppm above_limit above_90 above_600 above_10000 "
    "source_page extraction_method source_url law_status match_status lab_duplicate duplicate_of "
    "brand_status label_raw label_status claim_verdict verified_test_year year_basis batch_raw coverage "
    "law_name law_source_url law_effective_date match_note batch_note"
).split()


def clean(value):
    return " ".join(re.sub(r"\u00ad\s*", "", value).split())


def name_key(value):
    value = unicodedata.normalize("NFKC", clean(value)).casefold().replace("&", " and ")
    return " ".join(re.findall(r"[^\W_]+", value))


MANUFACTURER_ALIASES = {
    "causeway oaints lanka": "causeway paints lanka",
}


def manufacturer_key(value):
    name = clean(value).split(",", 1)[0]
    name = re.split(r"\b(?:plot|adm|estate)\b", name, flags=re.I)[0]
    key = name_key(name)
    key = re.sub(r"(?:\s+(?:pvt|private|co|company|ltd|limited|inc))+$", "", key)
    return MANUFACTURER_ALIASES.get(key, key)


def numeric_verdict(claim, value, bound, raw=""):
    """Compare mass fractions only. A strict claim excludes equality."""
    match = re.search(r"(less than|below|<|does not exceed|≤)\s*(\d+)\s*(ppm|mg/kg)\b", claim, re.I)
    if not match:
        return "Inconclusive" if re.search(r"\d+\s*mg\b", claim, re.I) else ""
    limit = Decimal(match[2])
    strict = match[1].lower() not in {"does not exceed", "≤"}
    if value:
        measured = Decimal(value)
        over = measured > limit or (strict and measured == limit)
        return "Exceeds stated limit" if over else "Within stated limit"
    if bound and (Decimal(bound) < limit or
                  (Decimal(bound) == limit and (not strict or raw.strip().startswith("<")))):
        return "Within stated limit"
    return "Inconclusive"


def label_status(raw, claim):
    if claim:
        return "Claim reported" if re.search(r"\b(lead|pb)\b", claim, re.I) else "Other label information"
    if raw.casefold() in {"no", "no.", "none", "lead-related label: n"}:
        return "No lead claim recorded by study"
    if raw.casefold() == "yes":
        return "Label present, wording unreported"
    return "Label data unavailable"


def measurement(raw, default=""):
    token = re.sub(r"[\s,]", "", raw).rstrip("*").upper()
    if token in {"", "-", "NA", "N/A"}:
        return "", "false", ""
    if token in {"ND", "N.D.", "BDL", "N/D"}:
        return "", "true", default
    if token.startswith(("<", "≤")):
        return "", "true", str(Decimal(token[1:]))
    return str(Decimal(token)), "false", ""


def exceeds(value, censor_limit, threshold):
    if value != "":
        return "true" if Decimal(value) > threshold else "false"
    if censor_limit != "" and Decimal(censor_limit) <= threshold:
        return "censored_below"
    return "unknown"


def exact_purchase_date(raw):
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d", "%d.%m.%Y", "%d.%m.%y"):
        try:
            return datetime.strptime(re.sub(r"\s+", "", raw), fmt).date()
        except ValueError:
            continue
    return None


def month_purchase_bounds(raw):
    value = re.sub(r"\s+", "", raw)
    for fmt in ("%Y/%m", "%Y-%m"):
        try:
            first = datetime.strptime(value, fmt).date()
            from calendar import monthrange
            return first.isoformat(), first.replace(day=monthrange(first.year, first.month)[1]).isoformat(), first.strftime("%B %Y")
        except ValueError:
            continue
    return None


def manufacture_floor(raw):
    """An identified manufacture month or year is an earliest possible purchase bound."""
    value = clean(raw).replace(",", "").replace(".", "")
    for fmt in ("%Y %b", "%Y %B", "%b %Y", "%B %Y", "%b-%y", "%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def is_bikram_sambat(report_id, raw):
    value = clean(raw)
    if not value:
        return False
    if re.search(r"\b20[78]\d\b", value):
        return True
    if report_id.startswith("nepal-") and re.fullmatch(r"7\d/\d{1,2}", value):
        return True
    return False


def parse_manufacture_date(report_id, source_page, raw):
    """Parse manufacture date without inventing days for month-only dates or fixing invalid dates."""
    value = clean(raw)
    if not value or value.casefold() in {"na", "n/a", "not given", "not mentioned", "-"}:
        return ""
    if is_bikram_sambat(report_id, value):
        return ""
    if report_id == "sri-lanka-2021":
        if str(source_page) == "17":
            # Table 1 uses day.month.year (or M.YYYY for month-only)
            if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", value):
                try:
                    return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
                except ValueError:
                    return ""
            if m := re.fullmatch(r"(\d{1,2})\.(\d{4})\.?", value):
                month, year = int(m.group(1)), int(m.group(2))
                return f"{year:04d}-{month:02d}" if 1 <= month <= 12 else ""
            return ""
        # Table 2 (p. 18) uses month/day/year (or Mon-YY for month-only)
        if m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value):
            try:
                return date(int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat()
            except ValueError:
                return ""
        try:
            parsed = datetime.strptime(value, "%b-%y")
            return f"{parsed.year:04d}-{parsed.month:02d}"
        except ValueError:
            return ""
    for fmt in ("%Y/%m/%d", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(re.sub(r"\s+", "", value), fmt).date().isoformat()
        except ValueError:
            continue
    for fmt in ("%Y %b", "%Y %B", "%b %Y", "%B %Y", "%b-%y", "%Y/%m", "%Y-%m"):
        try:
            parsed = datetime.strptime(value.replace(",", "").replace(".", ""), fmt)
            return f"{parsed.year:04d}-{parsed.month:02d}"
        except ValueError:
            continue
    if re.fullmatch(r"\d{4}", value):
        return value
    return ""


def label_evidence(report, code, raw, sample_page, context_page):
    """Use the wording reported for the individual sample when available."""
    claim = clean(raw)
    page = context_page if report == "india-cse-2009" else sample_page
    if report == "nepal-2021":
        claim = "lead-free" if claim.casefold() == "lead-free: yes" else ""
    elif report == "nepal-spray-2021":
        claim = "no added lead" if claim == "Lead-related label: Y" else ""
        page = "22"
    elif report == "india-2018" and code in {"TL-23", "TL-25"}:
        claim, page = "below 90 ppm", "23"
    elif quoted := re.search(r'["“]([^"”]+)["”]', claim):
        prefix = claim[:quoted.start()].strip()
        suffix = claim[quoted.end():].strip()
        if prefix and re.search(r"lead|pb", prefix, re.I):
            claim = claim.replace("“", '"').replace("”", '"')
        else:
            claim = f"{quoted.group(1)} {suffix}".strip() if suffix else quoted.group(1)
    elif claim.casefold() in {"yes", "no", "no.", "none", "n/a", "not mentioned", "ns mark", "not given", "-", "—"} or re.fullmatch(r"[-–—]+", claim):
        claim = ""
    return claim, page


ANONYMISED_BRAND = re.compile(r"^brand(?:\s+type)?\s+(?:[a-z]|\d+)$", re.I)


def normalize():
    sources = {row["report_id"]: row for row in read_csv(DATA / "source_manifest.csv")}
    studies = {(row["report_id"], row["country"]): row for row in read_csv(DATA / "studies.csv")}
    samples = []
    for path in sorted(EXTRACTED.glob("*.csv")):
        for row in read_csv(path):
            report = sources[row["report_id"]]
            study = studies[row["report_id"], row["country"]]
            brand = clean(row["brand_raw"])
            maker = clean(row["manufacturer_raw"])
            if ANONYMISED_BRAND.fullmatch(brand):
                label = ""
            else:
                stripped_brand = re.sub(r"\s+\([^)]*\)$", "", brand)
                label = name_key(stripped_brand)
            mkey = "" if maker == "N/A" else manufacturer_key(maker)
            start, end = study["purchase_start"], study["purchase_end"]
            purchase = exact_purchase_date(row["purchase_raw"])
            period = study["purchase_period"]
            if purchase and purchase.year <= int(report["year"]):
                start = end = period = purchase.isoformat()
            elif bounds := month_purchase_bounds(row["purchase_raw"]):
                start, end, period = bounds
            elif row["purchase_raw"] == "May 2009":
                start, end, period = "2009-05-01", "2009-05-31", "May 2009"
            elif row["report_id"] == "sri-lanka-2021":
                if str(row["source_page"]) == "17":
                    start, end, period = "2020-09-01", "2021-01-31", "September 2020–January 2021"
                else:
                    start, end, period = "2021-09-01", "2021-10-31", "September–October 2021"
            elif row["report_id"] == "india-2018" and (floor := manufacture_floor(row["manufacture_raw"])):
                start = floor.isoformat()
            sample_code = re.sub(r"\s+", "", row["sample_code"]).upper()
            raw_value = row["lead_ppm_raw"]
            measured = raw_value
            if row["report_id"] == "kenya-2017" and sample_code == "KEN-27" and raw_value == "97,00":
                measured = "97,000"  # Page 19 identifies the same sample and gives the full value.
            if row["report_id"] == "india-cse-2009" and sample_code in {"004", "008"} and raw_value == "0.00":
                measured = "ND"  # Page 16 clarifies that these two readings are non-detects.
            value, censored, bound = measurement(measured, study["censor_default_ppm"])
            claim, claim_page = label_evidence(
                row["report_id"], sample_code, row["label_claim"], row["source_page"], row["context_page"],
            )
            test_year = report["year"]
            if row["report_id"] == "india-2025":
                test_year = "2023"
            elif row["report_id"] == "india-cse-2009" and row["purchase_raw"] != "May 2009":
                test_year = "2008"
            dup_match = re.search(r"repeat\s+of\s+([A-Z]+)\s*-\s*(\d+)", row.get("source_cells", ""), re.I)
            lab_duplicate = "true" if dup_match else "false"
            duplicate_of = f"{row['report_id']}:{dup_match.group(1).upper()}-{dup_match.group(2)}" if dup_match else ""
            mfg_raw = clean(row["manufacture_raw"])
            mfg_date = parse_manufacture_date(row["report_id"], row["source_page"], mfg_raw)
            notes = []
            if is_bikram_sambat(row["report_id"], mfg_raw):
                notes.append("Bikram Sambat date, not converted")
            if mfg_date and end and mfg_date > end[:len(mfg_date)]:
                notes.append("chronology conflict in source")
            paint_type = row["paint_type"]
            paint_type_raw = clean(row.get("paint_type_raw", ""))
            if row["report_id"] == "kenya-2017":
                if sample_code in {"KEN-32", "KEN-40"}:
                    paint_type = "anticorrosive"
                    paint_type_raw = "anti-corrosive (Kenya PDF p. 20)"
                elif sample_code in {"KEN-37", "KEN-38"}:
                    paint_type_raw = "one of KEN-37/KEN-38 is the Sadolin anti-corrosive paint (<60 ppm, Kenya PDF p. 20; table omits colour)"
            verified = row["report_id"] in {"india-2025", "philippines-2023"}
            coverage = {
                "bangladesh-2025": "Only the 68 above 90 ppm were listed out of 161 tested. The other 93 are aggregate only.",
                "philippines-2022-spray": "Only 85 lab confirmations above 90 ppm are listed from 100 XRF screenings.",
                "indonesia-2021": "Table 10 covers 101 solvent-based samples out of 120 paints tested.",
            }.get(row["report_id"], "")
            samples.append({
                "match_note": "",
                "brand_status": "named" if label else ("anonymized" if brand else "undisclosed"),
                "label_raw": clean(row["label_claim"]),
                "label_status": label_status(clean(row["label_claim"]), claim),
                "claim_verdict": numeric_verdict(claim, value, bound, raw_value),
                "verified_test_year": test_year if verified else "",
                "year_basis": ("test" if verified else "collection" if row["report_id"] == "india-cse-2009" else "study"),
                "batch_raw": row.get("batch_raw", ""),
                "batch_note": ("Small image text, check characters against original"
                               if row["report_id"] == "indonesia-2021" and sample_code in {
                                   "IDA_167", "IDA_168", "IDA_169", "IDA_189", "IDA_190", "IDA_191",
                               } else ""),
                "coverage": coverage,
                "law_name": "", "law_source_url": "", "law_effective_date": "",
                "sample_id": row["report_id"] + ":" + sample_code,
                "report_id": row["report_id"], "country": row["country"], "study_year": report["year"],
                "purchase_raw": clean(row["purchase_raw"]),
                "purchase_period": period, "purchase_start": start, "purchase_end": end,
                "city": clean(row["city"]), "ngo": study["ngo"],
                "lab": clean(row.get("lab", "")) or study["lab"],
                "paint_type": paint_type,
                "paint_type_raw": paint_type_raw,
                "brand_raw": brand, "manufacturer_raw": maker,
                "manufacturer_key": mkey, "colour": clean(row["colour"]),
                "lead_ppm_raw": clean(row["lead_ppm_raw"]), "lead_ppm": value, "censored": censored,
                "censor_limit_ppm": bound, "label_claim": claim,
                "label_source_url": report["url"] + "#page=" + claim_page if claim else "",
                "test_year": test_year,
                "manufacture_raw": mfg_raw,
                "manufacture_date": mfg_date,
                "date_note": "; ".join(notes),
                "limit_in_force_ppm": "", "report_stated_limit_ppm": "",
                "above_limit": "unknown", "above_90": exceeds(value, bound, 90),
                "above_600": exceeds(value, bound, 600), "above_10000": exceeds(value, bound, 10000),
                "source_page": row["source_page"], "extraction_method": row["extraction_method"],
                "source_url": report["url"] + "#page=" + row["source_page"], "law_status": "",
                "brand_key": label, "match_status": "",
                "lab_duplicate": lab_duplicate, "duplicate_of": duplicate_of,
            })
    by_label = defaultdict(set)
    original = defaultdict(set)
    additions = {"bangladesh-2025", "indonesia-2021"}
    for sample in samples:
        label = sample["brand_key"]
        if not label:
            continue
        maker = sample["manufacturer_key"]
        if maker:
            sample["brand_key"] = f"{label} | {maker}"
        else:
            sample["brand_key"] = f"{label} | unverified | {sample['report_id']}"
        by_label[label].add(sample["brand_key"])
        if sample["report_id"] not in additions:
            original[label].add(sample["brand_key"])
    for sample in samples:
        if not sample["brand_key"]:
            continue
        label = sample["brand_key"].partition(" | ")[0]
        maker = sample["manufacturer_key"]
        # Retain the earlier review status. New overlaps are a separate, additive caution.
        has_other = len(by_label[label] if sample["report_id"] in additions else original[label]) > 1
        if len(by_label[label]) > 1 and not maker:
            sample["match_note"] = "possible match — not confirmed"
        if maker:
            sample["match_status"] = "name and manufacturer"
        elif has_other:
            sample["match_status"] = "possible match — not confirmed"
        else:
            sample["match_status"] = "manufacturer not reported"
    return samples


def save_samples(samples):
    write_csv(DATA / "samples.csv", SAMPLE_FIELDS, samples)
    brands = {}
    for sample in samples:
        if sample["brand_key"]:
            key = (sample["brand_key"], sample["brand_raw"], sample["manufacturer_raw"])
            brands[key] = {field: sample[field] for field in (
                "brand_key", "brand_raw", "manufacturer_raw", "manufacturer_key", "match_status"
            )}
    fields = ["brand_key", "brand_raw", "manufacturer_raw", "manufacturer_key", "match_status"]
    write_csv(DATA / "brands.csv", fields, (brands[key] for key in sorted(brands)))


if __name__ == "__main__":
    save_samples(normalize())
