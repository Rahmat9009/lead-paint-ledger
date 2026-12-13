"""Publisher-reported comparisons, kept out of the physical sample ledger."""

from collections import defaultdict
from pipeline.common import DATA, read_csv, write_csv
from pipeline.normalize import name_key, measurement


def product_histories(samples):
    index = {s["sample_id"]: s for s in samples}
    rows = read_csv(DATA / "reviewed" / "table2.csv")
    seen = set()
    for row in rows:
        latest = index[row["sample_id"]]
        key = (row["sample_id"], row["prior_year"])
        disputed = row["status"] == "disputed"
        product = row["product"].replace("Glossy Quick Dry", "Quick Dry")
        if (key in seen or latest["lab_duplicate"] == "true" or not latest["brand_key"]
                or latest["brand_raw"] != product or row["paint_type"] != latest["paint_type"]
                or latest["colour"].casefold() != row["colour"]
                or latest["verified_test_year"] != row["year"]
                or measurement(row["ppm"]) != measurement(latest["lead_ppm_raw"])
                or (row["printed_code"] != row["sample_id"].split(":")[1]) != disputed):
            raise ValueError(f"Table 2 conflicts with sample {key}")
        seen.add(key)
        earlier = index.get(row["prior_sample_id"])
        if row["prior_sample_id"] and (
            not earlier or earlier["lab_duplicate"] == "true" or not earlier["brand_key"]
            or earlier["country"] != latest["country"] or earlier["paint_type"] != latest["paint_type"]
            or earlier["study_year"] != row["prior_year"]
            or name_key(earlier["brand_raw"]) != name_key(product.split(" (")[0])
            or earlier["colour"].casefold().split()[-1] != row["colour"]
            or measurement(earlier["lead_ppm_raw"]) != measurement(row["prior_ppm"])
        ):
            raise ValueError(f"Earlier result conflicts with Table 2 {key}")
        # The indexed IPEN edition exposes Table 2 on physical page 21.
        url = latest["source_url"].split("#")[0].replace("october_2023-2_0.pdf", "october_2023-2.pdf")
        row.update(country=latest["country"], table_url=url + "#page=" + row["table_page"],
                   latest_url=latest["source_url"], prior_url=earlier["source_url"] if earlier else "",
                   prior_colour=earlier["colour"] if earlier else "", above_90=latest["above_90"])
    return rows


def save_histories(samples):
    rows = product_histories(samples)
    write_csv(DATA / "product_histories.csv", list(rows[0]), rows)


def by_sample():
    result = defaultdict(list)
    for row in read_csv(DATA / "product_histories.csv"):
        if row["status"] == "disputed":
            continue
        result[row["sample_id"]].append(row)
        if row["prior_sample_id"]:
            result[row["prior_sample_id"]].append(row)
    return result
