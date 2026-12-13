from collections import Counter
from decimal import Decimal

from pipeline.normalize import exceeds, measurement, normalize
from pipeline.validate import validate


def test_censoring_never_manufactures_a_measurement():
    assert measurement("<200") == ("", "true", "200")
    assert measurement("ND", "0.01") == ("", "true", "0.01")
    assert exceeds("", "200", 90) == "unknown"
    assert exceeds("", "90", 90) == "false"
    assert exceeds("90", "", 90) == "false"
    assert exceeds("90.01", "", 90) == "true"


def test_source_rows_keep_distinct_sample_ids_and_unlinked_results():
    samples = normalize()
    assert len({row["sample_id"] for row in samples}) == len(samples)
    counts = Counter(row["report_id"] for row in samples)
    assert counts["nepal-2021"] == 62
    assert counts["sri-lanka-2015"] == 56
    missing = next(row for row in samples if row["sample_id"] == "sri-lanka-2015:SRL-250")
    assert not missing["lead_ppm_raw"] and not missing["brand_key"]
    assert missing["above_90"] == "unknown"


def test_exactly_90_does_not_count_in_report_audit():
    audited = {row["report_id"]: row for row in validate(normalize())}
    assert audited["south-asia-2011"]["report_above_90"] == "17"
    assert audited["south-asia-2011"]["extracted_above_90"] == 16
    assert Decimal(audited["nepal-2021"]["extracted_max_ppm"]) == Decimal("22850.17")
