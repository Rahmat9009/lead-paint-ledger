"""Evidence checks for the expanded ledger. Runs offline from the committed extracts."""

from collections import Counter
from hashlib import sha256
import json

import pytest

from pipeline.analyze import apply_laws, label_comparisons, retest_radar, timeline_data
from pipeline.common import DATA, EXTRACTED, SOURCES, read_csv
from pipeline.histories import product_histories
from pipeline.normalize import normalize, numeric_verdict
from pipeline.validate import validate


@pytest.fixture(scope="module")
def samples():
    return apply_laws(normalize(), read_csv(DATA / "laws.csv"))


def fingerprint(rows):
    # Git on Windows can convert LF inside quoted, multiline CSV fields.
    data = [{k: v.replace("\r", "") for k, v in row.items()} for row in rows]
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def test_preserve_every_original_field_and_record(samples):
    # Digest from git show 5b58136:data/samples.csv, including all 41 legacy columns.
    baseline = [s for s in samples if s["report_id"] not in {"bangladesh-2025", "indonesia-2021"}]
    fields = list(read_csv(DATA / "samples.csv")[0])[:41]
    assert len(baseline) == 1164
    assert fingerprint([{k: s[k] for k in fields} for s in baseline]) == (
        "1d2fc89a7c78443e878355c74392582df7648ec4067640f06b0d1aeab4467d20")
    assert len({s["sample_id"] for s in samples}) == len(samples) == 1333
    assert sum(s["lab_duplicate"] == "false" for s in samples) == 1330
    assert len({s["report_id"] for s in samples}) == 23
    assert len({s["country"] for s in samples}) == 7


def test_esdo_partial_coverage(samples):
    rows = [s for s in samples if s["report_id"] == "bangladesh-2025"]
    assert fingerprint(read_csv(EXTRACTED / "bangladesh-2025.csv")) == (
        "dfe79c3a0d49f834826d586f6e12e545487c4bbf73188caac38efc1a32d9dd79")
    assert Counter(s["source_page"] for s in rows) == {"57": 3, "58": 28, "59": 37}
    assert len({(s["brand_raw"], s["colour"], s["paint_type_raw"], s["lead_ppm_raw"]) for s in rows}) == 68
    assert all(s["above_90"] == "true" and not s["limit_in_force_ppm"] and "161" in s["coverage"] for s in rows)
    values = [int(s["lead_ppm"]) for s in rows]
    assert [sum(x >= n for x in values) for n in (100001, 50000, 10000, 1000, 100)] == [2, 5, 18, 44, 68]
    assert max(values) == 190000
    audit = next(v for v in validate(samples) if v["report_id"] == "bangladesh-2025")
    assert (audit["report_n"], audit["report_percent_above_90"], audit["extracted_percent_above_90"]) == ("161", "42.2", "")
    laws = read_csv(DATA / "laws.csv")
    assert not any("bangladesh-2025" in str(entry) for entry in retest_radar(samples, laws))
    assert not any("bangladesh-2025" in str(entry) for entry in timeline_data(samples, laws))


def test_table_10_images_and_boundaries(samples):
    rows = [r for r in samples if r["report_id"] == "indonesia-2021"]
    assert fingerprint(read_csv(EXTRACTED / "indonesia-2021.csv")) == (
        "e40b070e7b04e15b14ff99653efe34f3f01143f83fd5dc3b2125a8b5996d0a84")
    assert Counter(s["source_page"] for s in rows) == dict(zip("44 45 46 47 48".split(), (22,24,21,24,10)))
    assert Counter(s["above_90"] for s in rows) == {"true": 78, "false": 4, "censored_below": 19}
    assert all(s["batch_raw"] and s["extraction_method"] == "image" and s["law_status"] == "unverified"
               and not s["limit_in_force_ppm"] and s["year_basis"] == "study" for s in rows)
    code = {s["sample_id"].split("_")[-1]: s for s in rows}
    assert len(code) == 101 and "134" not in code
    assert max(int(s["lead_ppm"] or 0) for s in rows) == int(code["131"]["lead_ppm"]) == 150000
    assert (code["132"]["lead_ppm_raw"], code["132"]["above_90"]) == ("90", "false")
    assert (code["212"]["lead_ppm_raw"], code["212"]["censor_limit_ppm"]) == ("< 70", "70")
    assert code["212"]["label_claim"] == "No Added Lead"
    assert code["225"]["manufacturer_raw"] == "N/A" and not code["225"]["manufacturer_key"]
    assert sum(bool(s["label_claim"]) for s in rows) == 11


def test_reported_histories(samples):
    records = product_histories(samples)
    assert len(records) == 19 and len({s["sample_id"] for s in records}) == 17
    assert sum(bool(r["prior_sample_id"]) for r in records) == 4
    assert all(not r["prior_sample_id"] for r in records if r["prior_year"] == "2015")
    spark = next(r for r in records if r["sample_id"].endswith(":IND-434"))
    assert (spark["prior_ppm"], spark["ppm"], spark["prior_sample_id"]) == ("118,417", "53,000", "india-2020:TL-30")
    disputed, = [r for r in records if r["status"] == "disputed"]
    assert disputed["sample_id"].endswith("PH-24") and disputed["printed_code"] == "PH-06"
    ph = [r for r in records if r["country"] == "Philippines"]
    assert sum(r["above_90"] == "unknown" for r in ph) == 8
    assert next(r for r in ph if r["sample_id"].endswith(":PH-06"))["product"].startswith("Challenger")


def test_claim_boundaries_and_scope(samples):
    assert numeric_verdict("below 90 ppm", "90", "") == "Exceeds stated limit"
    assert numeric_verdict("does not exceed 90 ppm", "90", "") == "Within stated limit"
    assert numeric_verdict("below 90 ppm", "", "200", "<200") == "Inconclusive"
    assert numeric_verdict("below 90 ppm", "", "90", "<90") == "Within stated limit"
    assert numeric_verdict("below 90 ppm", "", "90", "≤90") == "Inconclusive"
    assert numeric_verdict("Max Pb 600mg/ltr", "80", "") == "Inconclusive"
    assert not numeric_verdict("No added lead", "1000", "")
    rows = {r["sample_id"]: r for r in label_comparisons(samples)}
    assert {k for k, r in rows.items() if r["claim_verdict"] == "Exceeds stated limit"} == {
        "india-2018:TL-23", "india-2018:TL-25", "india-2019:TL-10", "india-2020:TL-17",
        "india-2020:TL-22", "india-2020:TL-25"}
    assert rows["india-2020:TL-22"]["lead_ppm"] == "240"
    assert rows["india-2025:IND-401"]["claim_verdict"] == "Inconclusive"
    assert rows["india-2025:IND-417"]["verified_test_year"] == "2023"
    assert rows["india-2025:IND-417"]["study_year"] == "2025"
    assert all(r["law_name"] and r["law_source_url"] for r in samples if r["limit_in_force_ppm"])
    assert all(not r["brand_key"] for r in samples if r["brand_status"] != "named")


def test_xrf_separate_from_laboratory(samples):
    rows = read_csv(DATA / "screening.csv")
    assert len({r["item_id"] for r in rows}) == len(rows) == 175
    assert len({r["source_row"] for r in rows}) == 175
    assert all(r["source_url"].endswith("/10444602") and r["category"] == "Paints" for r in rows)
    assert not {r["item_id"] for r in rows}.intersection(s["sample_id"] for s in samples)
    assert all(float(r["excel_raw"]) == float(r["highest_xrf_ppm"]) for r in rows)
    assert sum(r["individual_readings"] == "not supplied" for r in rows) == 72


@pytest.mark.parametrize("name", ["indonesia-2021", "bangladesh-2025"])
def test_reextract_when_available(name):
    path = SOURCES / (name + ".pdf")
    if not path.is_file():
        pytest.skip(f"Local source absent: {name}")
    import pymupdf
    from pipeline.extract import PARSERS
    with pymupdf.open(path) as doc:
        actual = list(PARSERS[name](doc))
    expected = read_csv(EXTRACTED / (name + ".csv"))
    assert len(actual) == len(expected)
    for extracted, saved in zip(actual, expected):
        assert all(saved[k] == str(v) for k, v in extracted.items())
