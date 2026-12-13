"""Release audit for Lead Paint Ledger: links, exports, brand pages, and PDF integrity."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.build_site import brand_path  # noqa: E402


class LinkCollector(HTMLParser):
    def __init__(self, html_file, docs_root, bad, remote):
        super().__init__()
        self.html_file = html_file
        self.docs_root = docs_root
        self.bad = bad
        self.remote = remote

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr not in {"href", "src"} or not value:
                continue
            ref = urlsplit(value)
            if ref.scheme in {"http", "https"}:
                self.remote.add(value.split("#", 1)[0])
            elif not ref.scheme and ref.path:
                target = self.html_file.parent / unquote(ref.path)
                if not target.is_file():
                    self.bad.append((str(self.html_file.relative_to(self.docs_root)), value))


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def verify_pdfs_and_manifest(rows, available_only=False):
    missing = []
    checked = 0
    sources_md = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
    pdf_pages = {}
    url_to_pdf = {}
    for line in sources_md.splitlines():
        m = re.match(
            r"\| (\S+\.pdf) \| (\d+) \| `([0-9a-f]{64})` \| \[[^\]]+\]\((https?://[^)]+)\) \|",
            line,
        )
        if not m:
            continue
        name, total, sha, url = m.groups()
        pdf_file = ROOT / "sources" / name
        pdf_pages[name] = int(total)
        url_to_pdf[url] = name
        if not pdf_file.is_file():
            missing.append(name)
            continue
        with pdf_file.open("rb") as fh:
            digest = hashlib.file_digest(fh, "sha256").hexdigest()
        if name == "india-2019.pdf" and digest == "441ed8fc76f99919e948c31bb8a21637b0ea86996bd4a2192eeaa30bc97a3312":
            # Separately pinned publisher revision. Require agreement on all 20 raw rows.
            from pipeline.extract import india_2019
            with pymupdf.open(pdf_file) as doc:
                original = load_csv(ROOT / "data" / "extracted" / "india-2019.csv")
                current = list(india_2019(doc))
                assert len(current) == len(original) == 20
                for new, old in zip(current, original):
                    assert all(str(v).replace("\r", "") == old[k].replace("\r", "") for k, v in new.items())
        else:
            assert digest == sha, f"SHA-256 mismatch for {name}: {digest} != {sha}"
        with pymupdf.open(pdf_file) as doc:
            assert len(doc) == int(total), f"Page count mismatch for {name}: {len(doc)} != {total}"
            checked += 1
    entries = [line for line in sources_md.splitlines() if re.match(r"\| \S+\.pdf \|", line)]
    assert checked + len(missing) == len(entries), "Unparsed SOURCES.md entries"

    manifest = load_csv(ROOT / "data" / "source_manifest.csv")
    extracted_reports = {r["report_id"]: r for r in manifest if r["status"].startswith("extracted")}
    row_reports = {r["report_id"] for r in rows}
    assert row_reports == set(extracted_reports), (
        f"Report ID mismatch between samples.csv and source_manifest.csv: "
        f"{row_reports ^ set(extracted_reports)}"
    )

    report_pages = {}
    for report_id, entry in extracted_reports.items():
        pdf_name = url_to_pdf.get(entry["url"])
        assert pdf_name, f"Manifest URL for {report_id} not mapped in SOURCES.md: {entry['url']}"
        report_pages[report_id] = pdf_pages[pdf_name]

    for row in rows:
        limit = report_pages[row["report_id"]]
        page = int(row["source_page"])
        assert 1 <= page <= limit, f"{row['sample_id']} source_page {page} outside 1..{limit}"
        if row["label_claim"]:
            assert row["label_source_url"] and "#page=" in row["label_source_url"], (
                f"{row['sample_id']} missing label_source_url #page="
            )
            label_page = int(row["label_source_url"].split("#page=")[-1])
            assert 1 <= label_page <= limit, (
                f"{row['sample_id']} label page {label_page} outside 1..{limit}"
            )

    if missing:
        print("Missing source files: " + ", ".join(missing), flush=True)
        assert available_only, "Full PDF verification requires all registered originals"
    return checked, len(extracted_reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-urls",
        action="store_true",
        help="Also probe external HTTP/HTTPS URLs from docs/, README.md, and DEMO.md.",
    )
    parser.add_argument("--available-only", action="store_true",
                        help="Audit site and available originals, explicitly report any missing PDFs.")
    args = parser.parse_args()

    docs_root = (ROOT / "docs").resolve()
    bad_links = []
    remote_urls = set()
    for html in docs_root.rglob("*.html"):
        LinkCollector(html, docs_root, bad_links, remote_urls).feed(html.read_text(encoding="utf-8"))
    assert not bad_links, f"Broken internal links: {bad_links}"

    data_rows = load_csv(ROOT / "data" / "samples.csv")
    docs_csv_rows = load_csv(docs_root / "samples.csv")
    docs_json_rows = json.loads((docs_root / "samples.json").read_text(encoding="utf-8"))
    assert docs_csv_rows == data_rows, "docs/samples.csv differs from data/samples.csv"
    assert docs_json_rows == data_rows, "docs/samples.json differs from data/samples.csv"
    assert len({r["sample_id"] for r in data_rows}) == len(data_rows), "Duplicate sample_id found"

    distinct_keys = {r["brand_key"] for r in data_rows if r["brand_key"]}
    expected_brand_files = {docs_root / brand_path(key) for key in distinct_keys}
    actual_brand_files = set((docs_root / "brands").glob("*.html"))
    assert actual_brand_files == expected_brand_files, (
        f"Brand pages mismatch: missing={len(expected_brand_files - actual_brand_files)}, "
        f"extra={len(actual_brand_files - expected_brand_files)}"
    )

    for name in ("label_vs_lab", "product_histories", "validation", "screening", "laws"):
        rows = load_csv(ROOT / "data" / (name + ".csv"))
        assert load_csv(docs_root / (name + ".csv")) == rows, name
        exported = json.loads((docs_root / (name + ".json")).read_text(encoding="utf-8"))
        if name == "laws":
            assert set(exported) == {s["country"] for s in data_rows}
            for country, rules in exported.items():
                assert [dict((k, v) for k, v in rule.items() if k != "date") for rule in rules] == [
                    r for r in rows if r["country"] == country
                ]
        else:
            assert exported == rows, name
    pdf_count, report_count = verify_pdfs_and_manifest(data_rows, args.available_only)
    mode = "Site and available-file audit" if args.available_only else "Release audit"
    physical_count = sum(r.get("lab_duplicate") != "true" for r in data_rows)
    print(
        f"{mode} passed: {len(data_rows)} measurement rows ({physical_count} physical samples) "
        f"across {report_count} reports agree in data/samples.csv, docs/samples.csv, and docs/samples.json; "
        f"{len(actual_brand_files)} brand pages match {len(distinct_keys)} distinct keys; "
        f"{pdf_count} PDFs hashed and page-bounded; 0 broken internal links.",
        flush=True,
    )

    if args.check_urls:
        for name in ("README.md", "DEMO.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            remote_urls.update(
                url.split("#", 1)[0]
                for url in re.findall(r"https?://[^)\s>]+", text)
                if "localhost:" not in url
            )

        def probe(url):
            cp = subprocess.run(
                ["curl.exe", "-LsS", "--max-time", "18", "-o", "NUL", "-w", "%{http_code}", url],
                capture_output=True,
                text=True,
            )
            print(cp.stdout or "ERR", url, flush=True)

        with ThreadPoolExecutor(10) as pool:
            list(pool.map(probe, sorted(remote_urls)))


if __name__ == "__main__":
    main()
