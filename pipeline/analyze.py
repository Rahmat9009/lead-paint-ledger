"""Apply purchase-time limits and compile country study timelines."""

from calendar import monthrange
from collections import defaultdict
from datetime import date
import json
import re

from pipeline.common import DATA, HOUSEHOLD, read_csv, write_csv
from pipeline.normalize import exceeds, manufacture_floor, normalize, save_samples


def date_bounds(value):
    if len(value) == 4:
        return date.fromisoformat(value + "-01-01"), date.fromisoformat(value + "-12-31")
    if len(value) == 7:
        first = date.fromisoformat(value + "-01")
        return first, first.replace(day=monthrange(first.year, first.month)[1])
    point = date.fromisoformat(value)
    return point, point


def law_at_purchase(sample, law):
    if not law or law["effective_date"] in {"", "UNVERIFIED"}:
        return "unverified", ""
    starts = sample["purchase_start"]
    ends = sample["purchase_end"]
    first, last = date_bounds(law["effective_date"])
    if ends and date.fromisoformat(ends) < first:
        return "before", ""
    if not starts or date.fromisoformat(starts) < last:
        return "purchase date uncertain", ""
    if law["transition_end"] and starts < law["transition_end"]:
        manufacturing = manufacture_floor(sample["manufacture_raw"])
        if not manufacturing or manufacturing < last:
            if manufacturing and ends and ends < law["transition_end"]:
                return "transition stock", ""
            return "transition eligibility uncertain", ""
    return "in force", law["limit_ppm"]


def apply_laws(samples, laws):
    by_scope = defaultdict(list)
    dated = [law for law in laws if law["effective_date"] not in {"", "UNVERIFIED"}]
    for law in sorted(dated, key=lambda row: date_bounds(row["effective_date"])[0], reverse=True):
        by_scope[law["country"], law["scope"]].append(law)
    for sample in samples:
        status, limit = "unverified", ""
        sample.update(law_name="", law_source_url="", law_effective_date="")
        for law in by_scope[sample["country"], sample["paint_type"]]:
            status, limit = law_at_purchase(sample, law)
            sample.update(law_name=law["law_name"], law_effective_date=law["effective_date"],
                          law_source_url=law["source_url"] + "#page=" + law["source_page"].split("-")[0])
            if status != "before":
                break
        sample["law_status"] = status
        sample["limit_in_force_ppm"] = limit
        sample["report_stated_limit_ppm"] = ""
        if (
            not limit
            and sample["report_id"] == "sri-lanka-2021"
            and sample["paint_type"] == "anticorrosive"
        ):
            # Gazette No. 1725/30 (Annex 1, p. 15) does not list anti-corrosive paints;
            # keep limit_in_force_ppm empty and record the report's p. 18 footnote separately.
            sample["law_status"] = "limit stated by the report (p. 18)"
            sample["report_stated_limit_ppm"] = "600"
        sample["above_limit"] = (
            exceeds(sample["lead_ppm"], sample["censor_limit_ppm"], int(limit)) if limit else "unknown"
        )
    return samples


def physical_samples(samples):
    """Return physical paint samples, excluding repeated lab duplicate measurements."""
    return [sample for sample in samples if sample.get("lab_duplicate") != "true"]


def eligible_for_comparison(samples):
    # ESDO lists only high results. Include the rows in search and evidence, never rankings.
    return [s for s in physical_samples(samples) if s["report_id"] != "bangladesh-2025"]


def timeline_data(samples, laws):
    sources = {row["report_id"]: row for row in read_csv(DATA / "source_manifest.csv")}
    studies_meta = {(row["report_id"], row["country"]): row for row in read_csv(DATA / "studies.csv")}
    selected = ("Bangladesh", "India", "Nepal", "Philippines", "Sri Lanka")
    notes = {
        "Bangladesh": (
            "Bangladesh Gazette Extraordinary of 4 July 2018 (S.R.O. No. 220-Law/2018, p. 3; cited as SRO No. 221-Law/2018 in ESDO/IPEN 2021, p. 16) "
            "made BDS 1423:2018, BDS 1827:2018, and BDS 1833:2018 (90 ppm total lead for household decorative and emulsion paints) "
            "mandatory two months after Gazette publication (September 2018). "
            "The 2021 study also tested 7 industrial and 7 anticorrosive paints outside that household scope."
        ),
        "Philippines": (
            "DENR DAO 2013-24 phased out lead >90 ppm in decorative paints by 31 December 2016 (effective 1 January 2017) "
            "and in industrial paints by 31 December 2019 (effective 1 January 2020). Earlier reports awaiting sample extraction: "
            "2013, 2015 and 2017. The 2023 report (p. 20) describes the 2017 decorative study as after the phase-out "
            "(those report-level figures — 61% of 122 decorative paints >90 ppm in 2013 and 23% of 104 in 2017 — are kept out of the sample totals). "
            "In 2023, beyond the 9 decorative samples below, 5/17 industrial, 1/6 anticorrosive, and 12/14 spray samples also exceeded 90 ppm; "
            "in 2020–2022, 85 of 100 XRF-screened imported spray paints were confirmed >90 ppm."
        ),
        "Sri Lanka": (
            "Gazette No. 1725/30 (effective 1 January 2013) sets 600 ppm for enamel and floor paints and 90 ppm for emulsion and toy paints. "
            "In 2021, all 13 enamel and 4 floor paint samples were below 90 ppm. "
            "Five of the 20 samples of other paint types exceeded 90 ppm. All five were lacquers or anticorrosives, and one exceeded 600 ppm."
        ),
    }
    timelines = []
    for country in selected:
        law = next((row for row in laws if row["country"] == country and row["scope"] == HOUSEHOLD), None)
        if not law:
            continue
        reports = defaultdict(list)
        allowed_types = {HOUSEHOLD, "enamel"} if country == "Sri Lanka" else {HOUSEHOLD}
        for sample in eligible_for_comparison(samples):
            if sample["country"] == country and sample["paint_type"] in allowed_types:
                reports[sample["report_id"]].append(sample)
        studies = []
        for report_id, rows in sorted(reports.items(), key=lambda item: (sources[item[0]]["year"], item[0])):
            checks = [exceeds(s["lead_ppm"], s["censor_limit_ppm"], int(law["limit_ppm"])) for s in rows]
            limited = [sample for sample in rows if sample["law_status"] == "in force"]
            above = [sample for sample in limited if sample["above_limit"] == "true"]
            brands = defaultdict(list)
            for sample in above:
                if sample["brand_key"]:
                    brands[sample["brand_key"]].append(sample)
            periods = {
                "before" if sample["law_status"] == "before" else
                "after" if sample["purchase_start"] and sample["purchase_start"] >= law["effective_date"] else
                "undated"
                for sample in rows
            }
            first_purchase = min((s["purchase_start"] for s in rows if s["purchase_start"]), default="")
            last_purchase = max((s["purchase_end"] for s in rows if s["purchase_end"]), default="")
            source = sources[report_id]
            study_meta = studies_meta[report_id, country]
            reported_purchase = study_meta["purchase_period"]
            if report_id == "india-cse-2009":
                reported_purchase = "November 2007–May 2008; May 2009 follow-up"
            studies.append({
                "report_id": report_id, "year": source["year"], "title": source["title"],
                "first_purchase": first_purchase, "last_purchase": last_purchase,
                "reported_purchase": reported_purchase, "url": rows[0]["source_url"],
                "period": next(iter(periods)) if len(periods) == 1 else "partly dated",
                "n": len(rows), "benchmark_above": checks.count("true"),
                "benchmark_measured_below": checks.count("false"),
                "benchmark_censored_below": checks.count("censored_below"),
                "benchmark_unknown": checks.count("unknown"), "legal_n": len(limited),
                "legal_above": len(above),
                "legal_measured_below": sum(s["above_limit"] == "false" for s in limited),
                "legal_censored_below": sum(s["above_limit"] == "censored_below" for s in limited),
                "legal_unknown": sum(s["above_limit"] == "unknown" for s in limited),
                "unnamed_above": sum(not s["brand_key"] for s in above),
                "brands": [{"name": group[0]["brand_raw"], "key": key, "samples": group}
                           for key, group in sorted(brands.items())],
            })
        timelines.append({"country": country, "law": law, "note": notes.get(country, ""), "studies": studies})
    return timelines


def cross_country_data(samples):
    """Group verified measurements by paint type and compatible identity."""
    confirmed = defaultdict(list)
    by_label = defaultdict(list)
    for sample in eligible_for_comparison(samples):
        if sample["above_90"] != "true":
            continue
        paint = sample["paint_type"]
        brand = sample["brand_key"]
        manufacturer = sample["manufacturer_key"]
        if brand:
            label = brand.partition(" | ")[0]
            by_label[label, paint].append(sample)
            if " | unverified | " not in brand:
                confirmed["Brand", brand, paint].append(sample)
        if manufacturer:
            confirmed["Manufacturer", manufacturer, paint].append(sample)
    results = []
    confirmed_labels = set()
    for (kind, key, paint), matches in confirmed.items():
        countries = sorted({row["country"] for row in matches})
        if len(countries) < 2:
            continue
        if kind == "Brand":
            confirmed_labels.add((key.partition(" | ")[0], paint))
        display = matches[0]["brand_raw"] if kind == "Brand" else key.title()
        results.append({
            "name": display, "kind": kind, "paint_type": paint, "countries": countries,
            "match_status": "Manufacturer identified in every sample", "samples": matches,
        })
    for (label, paint), matches in by_label.items():
        if (label, paint) in confirmed_labels:
            continue
        countries = sorted({row["country"] for row in matches})
        if len(countries) < 2:
            continue
        if not any(not row["manufacturer_key"] for row in matches):
            continue
        results.append({
            "name": matches[0]["brand_raw"], "kind": "Brand", "paint_type": paint, "countries": countries,
            "match_status": "Possible match — not confirmed (separate country/report pages)", "samples": matches,
        })
    return sorted(results, key=lambda row: (row["match_status"].startswith("Possible"),
                                            -len(row["countries"]), row["name"].casefold()))


def claim_basis(sample):
    if sample["report_id"] == "india-2018":
        return "report description"
    if sample["report_id"] in {"nepal-2021", "nepal-spray-2021"}:
        return "report-coded answer"
    return "quoted can wording"


def label_vs_lab(samples):
    claims = re.compile(r"\b(?:(?:lead|pb)[\s-]+free|no[\s-]+(?:added[\s-]+)?(?:lead|pb)|(?:lead|pb)[\s-]+safe)\b", re.I)
    return sorted(
        (dict(sample, claim_basis=claim_basis(sample)) for sample in physical_samples(samples)
         if sample["above_limit"] == "true" and sample["lead_ppm"] and claims.search(sample["label_claim"])),
        key=lambda sample: (sample["country"], sample["test_year"], sample["sample_id"]),
    )


def label_comparisons(samples):
    """Keep the existing qualitative index and add numeric outcomes regardless of law."""
    selected = {s["sample_id"]: s for s in label_vs_lab(samples)}
    for s in physical_samples(samples):
        if s["claim_verdict"] or (s["report_id"] == "indonesia-2021" and s["label_claim"]):
            selected[s["sample_id"]] = dict(s, claim_basis=claim_basis(s))
    return sorted(selected.values(), key=lambda s: (s["country"], s["test_year"], s["sample_id"]))


_VARIANT_GENERIC = {
    "paint", "paints", "spray", "aerosol", "enamel", "synthetic", "lacquer",
    "coating", "coatings", "primer", "premium", "deluxe", "delux", "gloss",
    "glossy", "decorative", "industrial", "quick", "dry", "fast",
}
_VARIANT_STOP_PREFIX = {"new", "super", "sun", "star", "moon", "home", "gold", "king", "one"}


def _variant_core(brand):
    cleaned = re.sub(r"\([^)]*\)", " ", brand)
    return tuple(t for t in re.findall(r"[a-z0-9]+", cleaned.casefold()) if t not in _VARIANT_GENERIC)


def _attach_related_variants(rows):
    by_country = defaultdict(list)
    for row in rows:
        by_country[row["country"]].append(row)
    for group in by_country.values():
        cores = {r["brand_key"]: _variant_core(r["brand"]) for r in group}
        adj = defaultdict(set)
        for i, a in enumerate(group):
            ca = cores[a["brand_key"]]
            if not ca:
                continue
            for b in group[i + 1:]:
                cb = cores[b["brand_key"]]
                if not cb:
                    continue
                same = ca == cb
                a_prefix = len(ca) < len(cb) and cb[:len(ca)] == ca and len(ca[0]) >= 3 and ca[0] not in _VARIANT_STOP_PREFIX
                b_prefix = len(cb) < len(ca) and ca[:len(cb)] == cb and len(cb[0]) >= 3 and cb[0] not in _VARIANT_STOP_PREFIX
                if same or a_prefix or b_prefix:
                    adj[a["brand_key"]].add(b["brand_key"])
                    adj[b["brand_key"]].add(a["brand_key"])
        by_key = {r["brand_key"]: r for r in group}
        for row in group:
            others = sorted(
                (by_key[k] for k in adj[row["brand_key"]]),
                key=lambda x: (x["brand"].casefold(), x["last_test_year"], x["brand_key"]),
            )
            row["related_variants"] = [
                {"brand": o["brand"], "brand_key": o["brand_key"], "last_test_year": o["last_test_year"]}
                for o in others
            ]
    return rows


def retest_radar(samples, laws):
    by_brand = defaultdict(list)
    by_scope = defaultdict(list)
    for law in laws:
        if law["effective_date"] not in {"", "UNVERIFIED"}:
            by_scope[law["country"], law["scope"]].append(law)
    for sample in eligible_for_comparison(samples):
        if sample["brand_key"]:
            by_brand[sample["country"], sample["brand_key"]].append(sample)
    result = []
    for (country, brand_key), history in by_brand.items():
        year = max(int(sample["test_year"]) for sample in history)
        last = [sample for sample in history if int(sample["test_year"]) == year]
        applicable = [sample for sample in last if sample["limit_in_force_ppm"]]
        above = [sample for sample in applicable if sample["above_limit"] == "true"]
        if above:
            legal_result = "yes"
        elif len(applicable) == len(last) and all(s["above_limit"] in {"false", "censored_below"} for s in applicable):
            legal_result = "no"
        elif all(s["law_status"] in {"before", "transition stock"} for s in last):
            legal_result = "no binding limit at purchase"
        else:
            legal_result = "unknown"
        after = set()
        unresolved_date = False
        verified_scope = False
        above_later = []
        above_90_before_law = False
        for sample in last:
            scoped = by_scope[country, sample["paint_type"]]
            verified_scope |= bool(scoped)
            for law in scoped:
                first, final = date_bounds(law["effective_date"])
                if first.year > year or (sample["law_status"] == "before" and sample["purchase_end"] and date.fromisoformat(sample["purchase_end"]) < first):
                    after.add((law["effective_date"], law["limit_ppm"], law["scope"], law["source_url"], law["source_page"]))
                    if exceeds(sample["lead_ppm"], sample["censor_limit_ppm"], int(law["limit_ppm"])) == "true":
                        above_later.append(sample)
                    if sample["law_status"] == "before" and sample["above_90"] == "true":
                        above_90_before_law = True
                elif first.year <= year <= final.year:
                    start = sample["purchase_start"]
                    if not start or date.fromisoformat(start) < final:
                        unresolved_date = True
        after_status = "yes" if after else ("unknown" if unresolved_date or not verified_scope else "no")
        result.append({
            "country": country, "brand_key": brand_key, "brand": last[0]["brand_raw"],
            "manufacturer": last[0]["manufacturer_raw"],
            "year_basis": last[0]["year_basis"] if len({s["year_basis"] for s in last}) == 1 else "study or test",
            "law_sources": sorted({(s["law_name"], s["law_source_url"]) for s in applicable}),
            "last_test_year": year, "last_test_rows": len(last), "last_above_limit": legal_result,
            "last_above_count": len(above), "law_after_test": after_status,
            "follow_up_candidate": bool(above),
            "above_90_before_law": above_90_before_law,
            "above_later_limit": bool(above_later),
            "later_laws": [dict(zip(("effective_date", "limit_ppm", "scope", "source_url", "source_page"), law))
                           for law in sorted(after)],
            "test_sources": sorted({(s["report_id"], s["source_page"], s["source_url"]) for s in last}),
            "related_variants": [],
        })
    _attach_related_variants(result)
    return sorted(result, key=lambda row: (not row["follow_up_candidate"], not row["above_90_before_law"],
                                          row["last_test_year"], row["country"], row["brand"].casefold(), row["brand_key"]))


def main():
    laws = read_csv(DATA / "laws.csv")
    samples = apply_laws(normalize(), laws)
    from pipeline.histories import save_histories
    save_histories(samples)
    save_samples(samples)
    (DATA / "timelines.json").write_text(
        json.dumps(timeline_data(samples, laws), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DATA / "cross_country.json").write_text(
        json.dumps(cross_country_data(samples), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    fields = ["sample_id", "brand_raw", "country", "test_year", "label_claim", "claim_basis", "lead_ppm",
              "limit_in_force_ppm", "source_page", "source_url", "label_source_url", "lead_ppm_raw",
              "claim_verdict", "year_basis", "study_year", "law_name", "law_source_url", "above_limit"]
    write_csv(DATA / "label_vs_lab.csv", fields,
              ({field: sample[field] for field in fields} for sample in label_comparisons(samples)))
    (DATA / "retest_radar.json").write_text(
        json.dumps(retest_radar(samples, laws), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
