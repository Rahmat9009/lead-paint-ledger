from collections import Counter
from decimal import Decimal

from pipeline.analyze import apply_laws, label_vs_lab, retest_radar, timeline_data
from pipeline.common import DATA, read_csv
from pipeline.normalize import exceeds, measurement, normalize
from pipeline.validate import validate


def test_censoring_never_manufactures_a_measurement():
    assert measurement("<200") == ("", "true", "200")
    assert measurement("<60") == ("", "true", "60")
    assert measurement("ND", "0.01") == ("", "true", "0.01")
    assert exceeds("", "200", 90) == "unknown"
    assert exceeds("", "100", 90) == "unknown"
    assert exceeds("", "90", 90) == "censored_below"
    assert exceeds("", "60", 90) == "censored_below"
    assert exceeds("90", "", 90) == "false"
    assert exceeds("90.01", "", 90) == "true"
    laws = read_csv(DATA / "laws.csv")
    samples = apply_laws(normalize(), laws)
    by_id = {row["sample_id"]: row for row in samples}
    assert by_id["bangladesh-2021:BGD-301"]["above_limit"] == "censored_below"
    assert by_id["philippines-2023:PH-01"]["above_limit"] == "unknown"
    for country in timeline_data(samples, laws):
        for study in country["studies"]:
            assert (
                study["benchmark_above"]
                + study["benchmark_measured_below"]
                + study["benchmark_censored_below"]
                + study["benchmark_unknown"]
                == study["n"]
            )
            assert (
                study["legal_above"]
                + study["legal_measured_below"]
                + study["legal_censored_below"]
                + study["legal_unknown"]
                == study["legal_n"]
            )


def test_source_rows_keep_distinct_sample_ids_and_unlinked_results():
    samples = normalize()
    assert len({row["sample_id"] for row in samples}) == len(samples)
    assert all(row["source_url"].lower().endswith(f".pdf#page={row['source_page']}") for row in samples)
    assert all(
        not row["label_claim"] or ".pdf#page=" in row["label_source_url"].lower()
        for row in samples
    )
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
    assert audited["bangladesh-2021"]["ipen_check"] == "matches"
    assert audited["philippines-2023"]["ipen_check"] == "matches"
    assert audited["sri-lanka-2021"]["ipen_check"] == "matches"
    assert audited["india-2020"]["extracted_above_10000"] == 19
    assert audited["india-2020"]["ipen_percent_above_10000"] == "46"
    assert audited["india-2020"]["ipen_check"] == "differs (% above 10,000, max)"
    assert audited["kenya-2017"]["ipen_check"] == "differs (% above 90)"


def test_purchase_time_comparisons_respect_effective_dates_and_stock_window():
    samples = {row["sample_id"]: row for row in apply_laws(normalize(), read_csv(DATA / "laws.csv"))}
    demo = samples["nepal-2021:NPL2"]
    assert (demo["limit_in_force_ppm"], demo["above_limit"], demo["source_page"]) == ("90", "true", "43")
    assert samples["global-2009:SRL08"]["law_status"] == "before"
    assert samples["sri-lanka-2015:SRL-250"]["above_limit"] == "unknown"
    assert samples["india-2020:TL-12"]["law_status"] == "transition eligibility uncertain"
    assert samples["india-2020:TL-28"]["above_limit"] == "true"


def test_label_comparison_requires_an_affirmative_claim_and_a_binding_limit():
    samples = apply_laws(normalize(), read_csv(DATA / "laws.csv"))
    results = {row["sample_id"]: row for row in label_vs_lab(samples)}
    assert len(results) == 17
    assert sum(r["claim_basis"] == "quoted can wording" for r in results.values()) == 11
    assert sum(r["claim_basis"] == "report-coded answer" for r in results.values()) == 6
    assert results["nepal-2021:NPL4"]["claim_basis"] == "report-coded answer"
    assert results["philippines-2023:PH-36"]["claim_basis"] == "quoted can wording"
    assert results["india-2025:IND-417"]["test_year"] == "2023"
    assert results["nepal-spray-2021:NPL1"]["label_source_url"].endswith("#page=22")
    assert results["philippines-2023:PH-36"]["lead_ppm"] == "78000"
    assert results["philippines-2023:PH-37"]["label_claim"] == "No Pb"
    assert results["bangladesh-2021:BGD-339"]["lead_ppm"] == "22000"
    assert "india-2019:TL-06" in results
    assert "india-2019:TL-19" not in results
    assert "nepal-2021:NPL50" not in results
    assert "kenya-2017:KEN-35" not in results


def test_lab_duplicates_stay_visible_but_excluded_from_totals_and_timelines():
    laws = read_csv(DATA / "laws.csv")
    samples = apply_laws(normalize(), laws)
    in19 = [row for row in samples if row["report_id"] == "india-2019"]
    dups = [row for row in in19 if row["lab_duplicate"] == "true"]
    assert len(in19) == 20 and len(dups) == 3
    assert {row["sample_id"]: row["duplicate_of"] for row in dups} == {
        "india-2019:TL-18": "india-2019:TL-09",
        "india-2019:TL-19": "india-2019:TL-06",
        "india-2019:TL-20": "india-2019:TL-11",
    }
    india = next(c for c in timeline_data(samples, laws) if c["country"] == "India")
    study_2019 = next(s for s in india["studies"] if s["report_id"] == "india-2019")
    assert (study_2019["n"], study_2019["benchmark_above"], study_2019["legal_n"], study_2019["legal_above"]) == (17, 17, 17, 17)
    audited = {row["report_id"]: row for row in validate(samples)}
    assert audited["india-2019"]["extracted_n"] == 17


def test_sri_lanka_2021_labs_types_dates_alias_footnote_and_urls():
    laws = read_csv(DATA / "laws.csv")
    samples = {row["sample_id"]: row for row in apply_laws(normalize(), laws)}
    sl = {k: v for k, v in samples.items() if v["report_id"] == "sri-lanka-2021"}
    assert len(sl) == 37
    assert all(
        v["source_url"].startswith("https://ipen.org/sites/default/files/documents/2021_lead_report_cej_oki_joint_study_0.pdf#page=")
        for v in sl.values()
    )
    assert sl["sri-lanka-2021:SL21-01"]["lab"] == "SGS Galson Laboratories (USA)"
    assert sl["sri-lanka-2021:SL21-30"]["lab"] == "SGS Galson Laboratories (USA)"
    assert sl["sri-lanka-2021:SL21-31"]["lab"] == "SGS Lanka (Pvt) Ltd"
    assert sl["sri-lanka-2021:SL21-37"]["lab"] == "SGS Lanka (Pvt) Ltd"
    assert (sl["sri-lanka-2021:SL21-01"]["purchase_period"], sl["sri-lanka-2021:SL21-01"]["purchase_start"], sl["sri-lanka-2021:SL21-01"]["purchase_end"]) == ("September 2020–January 2021", "2020-09-01", "2021-01-31")
    assert (sl["sri-lanka-2021:SL21-30"]["purchase_period"], sl["sri-lanka-2021:SL21-30"]["purchase_end"]) == ("September 2020–January 2021", "2021-01-31")
    assert (sl["sri-lanka-2021:SL21-31"]["purchase_period"], sl["sri-lanka-2021:SL21-31"]["purchase_start"], sl["sri-lanka-2021:SL21-31"]["purchase_end"]) == ("September–October 2021", "2021-09-01", "2021-10-31")
    assert sl["sri-lanka-2021:SL21-37"]["purchase_period"] == "September–October 2021"
    timelines = {c["country"]: c for c in timeline_data(list(samples.values()), laws)}
    india_studies = {s["report_id"]: s for s in timelines["India"]["studies"]}
    assert india_studies["india-cse-2009"]["reported_purchase"] == "November 2007–May 2008; May 2009 follow-up"
    assert india_studies["india-2015"]["reported_purchase"] == "October 2014–February 2015"
    assert india_studies["india-2025"]["reported_purchase"] == "February–May 2023"
    for country in timelines.values():
        for st in country["studies"]:
            assert not (len(st["reported_purchase"]) == 10 and st["reported_purchase"][4] == "-"), st
    assert (sl["sri-lanka-2021:SL21-01"]["paint_type"], sl["sri-lanka-2021:SL21-01"]["paint_type_raw"]) == ("enamel", "Enamel")
    assert (sl["sri-lanka-2021:SL21-22"]["paint_type"], sl["sri-lanka-2021:SL21-22"]["paint_type_raw"]) == ("auto paint", "Auto paint")
    assert (sl["sri-lanka-2021:SL21-31"]["paint_type"], sl["sri-lanka-2021:SL21-31"]["paint_type_raw"]) == ("hammer finish", "Hammer Finish")
    assert (sl["sri-lanka-2021:SL21-37"]["paint_type"], sl["sri-lanka-2021:SL21-37"]["paint_type_raw"]) == ("roofing paint", "Roofing Paint (solvent base)")
    # Binding limits only for Gazette-covered enamel and floor paint; anti-corrosive uses report-stated limit only
    assert sl["sri-lanka-2021:SL21-01"]["limit_in_force_ppm"] == "600"
    assert sl["sri-lanka-2021:SL21-06"]["limit_in_force_ppm"] == "600"
    assert sl["sri-lanka-2021:SL21-08"]["limit_in_force_ppm"] == ""
    assert sl["sri-lanka-2021:SL21-08"]["report_stated_limit_ppm"] == "600"
    assert sl["sri-lanka-2021:SL21-08"]["law_status"] == "limit stated by the report (p. 18)"
    assert sl["sri-lanka-2021:SL21-17"]["limit_in_force_ppm"] == ""
    # Dates: table 1 d.m.y, table 2 m/d/y, invalid -> empty, month-only -> YYYY-MM
    assert sl["sri-lanka-2021:SL21-01"]["manufacture_date"] == "2019-12-16"
    assert sl["sri-lanka-2021:SL21-13"]["manufacture_date"] == "2014-08"
    assert sl["sri-lanka-2021:SL21-18"]["manufacture_date"] == "2020-02"
    assert sl["sri-lanka-2021:SL21-27"]["manufacture_date"] == ""
    assert sl["sri-lanka-2021:SL21-31"]["manufacture_date"] == "2021-06-25"
    assert sl["sri-lanka-2021:SL21-32"]["manufacture_date"] == "2018-10-01"
    assert sl["sri-lanka-2021:SL21-36"]["manufacture_date"] == "2016-06"
    # Manufacturer alias keeps raw text
    assert sl["sri-lanka-2021:SL21-31"]["manufacturer_raw"] == "CAUSEWAY OAINTS LANKA (PVT)LTD"
    assert sl["sri-lanka-2021:SL21-31"]["manufacturer_key"] == sl["sri-lanka-2021:SL21-02"]["manufacturer_key"] == "causeway paints lanka"


def test_radar_ranks_latest_binding_exceedances_and_pre_law_brands():
    laws = read_csv(DATA / "laws.csv")
    samples = apply_laws(normalize(), laws)
    rows = retest_radar(samples, laws)
    flagged = [row for row in rows if row["follow_up_candidate"]]
    assert flagged
    assert [row["last_test_year"] for row in flagged] == sorted(row["last_test_year"] for row in flagged)
    kenya = next(row for row in rows if row["country"] == "Kenya" and row["brand"] == "Molar Paints")
    assert kenya["law_after_test"] == "yes"
    assert kenya["last_above_limit"] == "no binding limit at purchase"
    assert kenya["above_90_before_law"] and not kenya["follow_up_candidate"]
    bosny = next(row for row in rows if row["country"] == "Nepal" and row["brand"] == "Bosny")
    assert bosny["last_test_year"] == 2021 and bosny["follow_up_candidate"]
    assert bosny["last_above_count"] == 1
    bd = next(row for row in rows if row["country"] == "Bangladesh" and row["brand"] == "Alfa")
    assert bd["last_test_year"] == 2015 and bd["above_90_before_law"] and not bd["follow_up_candidate"]
    sinag = next(row for row in rows if row["country"] == "Philippines" and row["brand"] == "Sinag Paint Aerosol")
    related_names = {v["brand"] for v in sinag["related_variants"]}
    assert {"Sinag", "Sinag Spray Paint"}.issubset(related_names)


def test_search_clear_filters_restores_all_rows():
    import shutil
    import subprocess
    from pathlib import Path

    search_js = Path("docs/search.js").read_text(encoding="utf-8")
    assert "setTimeout(update, 0)" in search_js
    node = shutil.which("node")
    if not node:
        return
    harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync("docs/search.js", "utf8");
const makeField = () => ({ value: "", options: [] });
const fields = Object.fromEntries(["brand","manufacturer","country","year","colour","kind","sample","report"]
    .map(k => [k, makeField()]));
const listeners = {};
const form = {
  elements: { namedItem: (name) => fields[name] },
  dispatchEvent() {},
  addEventListener: (type, fn) => { (listeners[type] ||= []).push(fn); },
  reset() {
    for (const fn of listeners.reset || []) fn({ preventDefault() {} });
    // Mirror browser behavior: form values clear after the reset event handler returns (before macrotasks).
    for (const f of Object.values(fields)) f.value = "";
  },
};
const rows = [
  { dataset: { brand: "Alpha", manufacturer: "Acme", country: "India", year: "2020", duplicate: "false" }, hidden: false },
  { dataset: { brand: "Beta", manufacturer: "BCo", country: "Nepal", year: "2021", duplicate: "false" }, hidden: false },
];
const count = { textContent: "" };
const named = { checked: false };
const latest = { replaceChildren() {} };
for (const row of rows) {
  row.querySelector = () => null;
  Object.assign(row.dataset, {colour:"red", kind:"enamel", id:"sample", report:"study"});
}
const pager = { hidden: true };
const previous = { disabled: true, addEventListener() {} };
const next = { disabled: true, addEventListener() {} };
const ctx = {
  document: {
    getElementById: (id) => ({ filters: form, "result-count": count, pager, previous, next, named, latest,
      empty:{}, retry:{}, active:{}, page:{}, coverage:{}, research:{} })[id],
    querySelector: () => null,
    querySelectorAll: () => rows,
  },
  location: { search: "", pathname: "/search.html" },
  history: { replaceState() {} },
  Event, window: { addEventListener() {} },
  URLSearchParams,
  setTimeout,
  queueMicrotask,
};
vm.runInNewContext(code, ctx);
if (rows.filter((r) => !r.hidden).length !== 2) throw new Error("Initial rows not shown");
fields.brand.value = "zzzz-no-match";
for (const fn of listeners.input || []) fn({target: fields.brand});
if (rows.filter((r) => !r.hidden).length !== 0) throw new Error("Zero-match query did not hide rows");
if (count.textContent !== "No matching test found.") throw new Error("Unexpected count: " + count.textContent);
form.reset();
setTimeout(() => {
  if (rows.filter((r) => !r.hidden).length !== 2) {
    console.error("Rows not restored after reset:", rows.map((r) => r.hidden), count.textContent);
    process.exit(1);
  }
  if (!count.textContent.startsWith("2 matching samples")) {
    console.error("Count not restored:", count.textContent);
    process.exit(1);
  }
}, 20);
"""
    cp = subprocess.run([node, "-e", harness], capture_output=True, text=True, check=False)
    assert cp.returncode == 0, cp.stderr + cp.stdout


def test_brand_identity_only_merges_confirmed_name_and_manufacturer():
    samples = normalize()
    kenya_galaxy = [s for s in samples if s["report_id"] == "kenya-2017" and s["brand_raw"] == "Galaxy"]
    assert kenya_galaxy
    assert all(s["brand_key"] == "galaxy | unverified | kenya-2017" for s in kenya_galaxy)
    assert all("venus" not in s["brand_key"] for s in kenya_galaxy)
    assert all(s["match_status"] == "possible match — not confirmed" for s in kenya_galaxy)
    india20_galaxy = [s for s in samples if s["report_id"] == "india-2020" and s["brand_raw"] == "Galaxy"]
    assert india20_galaxy and all(s["brand_key"] == "galaxy | venus paints" for s in india20_galaxy)
    for brand_name in ("Glory", "Galaxy", "Brolac", "Ujala"):
        rows = [s for s in samples if s["brand_key"].partition(" | ")[0] == brand_name.lower()]
        by_key = {s["brand_key"] for s in rows}
        assert len(by_key) >= 2, (brand_name, by_key)
        for key in by_key:
            subset = [s for s in rows if s["brand_key"] == key]
            if " | unverified | " in key:
                assert len({s["report_id"] for s in subset}) == 1
    # Confirmed same name + same manufacturer merges across reports
    nerolac_knp = [s for s in samples if s["brand_key"] == "nerolac | kansai nerolac paints"]
    assert {s["country"] for s in nerolac_knp} == {"India", "Nepal"}


def test_bikram_sambat_and_chronology_conflicts_are_flagged_without_inventing_dates():
    samples = {row["sample_id"]: row for row in normalize()}
    npl7 = samples["nepal-2021:NPL7"]
    assert npl7["manufacture_raw"] == "8/8/2077"
    assert npl7["manufacture_date"] == ""
    assert npl7["date_note"] == "Bikram Sambat date, not converted"
    npl41 = samples["nepal-2021:NPL41"]
    assert npl41["manufacture_raw"] == "76/7"
    assert npl41["manufacture_date"] == ""
    assert npl41["date_note"] == "Bikram Sambat date, not converted"
    assert all(not (s["manufacture_date"] and s["manufacture_date"][:4] >= "2050") for s in samples.values())
    ind579 = samples["india-2013:IND-579"]
    assert ind579["purchase_raw"] == "1/11/2012"
    assert ind579["manufacture_raw"] == "Dec-12"
    assert ind579["date_note"] == "chronology conflict in source"
    conflicts = [s for s in samples.values() if s["report_id"] == "india-2013" and s["date_note"] == "chronology conflict in source"]
    assert len(conflicts) == 20


def test_kenya_anticorrosive_annotations_and_bangladesh_gazette_source():
    samples = {row["sample_id"]: row for row in normalize()}
    assert samples["kenya-2017:KEN-32"]["paint_type"] == "anticorrosive"
    assert samples["kenya-2017:KEN-40"]["paint_type"] == "anticorrosive"
    assert "p. 20" in samples["kenya-2017:KEN-32"]["paint_type_raw"]
    assert "p. 20" in samples["kenya-2017:KEN-37"]["paint_type_raw"]
    assert "p. 20" in samples["kenya-2017:KEN-38"]["paint_type_raw"]
    bd_laws = [row for row in read_csv(DATA / "laws.csv") if row["country"] == "Bangladesh"]
    assert bd_laws and all("26670_89189.pdf" in row["source_url"] and row["source_page"] == "3" for row in bd_laws)
