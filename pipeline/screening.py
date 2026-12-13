"""Reproduce the separate Pure Earth XRF extract from the pinned Zenodo workbook."""

import argparse
from collections import Counter
from hashlib import md5
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pipeline.common import DATA, write_csv

SOURCE = "https://zenodo.org/records/10444602"
MD5 = "71592623c8361a104c467cff05b7b791"
AREAS = {"India - Maharashtra", "India - Uttar Pradesh", "India - Tamil Nadu",
         "Nepal", "Bangladesh", "Philippines", "Indonesia", "Kenya", "Sri Lanka"}


def xml_rows(archive, index, strings):
    """Read the underlying Excel cells directly, independently of openpyxl."""
    root = ET.fromstring(archive.read(f"xl/worksheets/sheet{index}.xml"))
    for row in root.iterfind(".//{*}row"):
        cells = {}
        for cell in row.findall("{*}c"):
            value = cell.findtext("{*}v")
            if value is None:
                continue
            if cell.get("t") == "s":
                value = strings[int(value)]
            cells[re.sub("[0-9]", "", cell.get("r"))] = value
        yield int(row.get("r")), cells


def extract(path):
    from openpyxl import load_workbook
    if md5(path.read_bytes()).hexdigest() != MD5:
        raise ValueError("Workbook differs from Zenodo 10444602")
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        codebook = list(book["Coding"].values)
        areas = {r[5]: r[6] for r in codebook if r[6] in AREAS}
        category, = [r[1] for r in codebook if r[2] == "Paints"]
        data = list(book["Data"].values)
    finally:
        book.close()
    if (data[0][13], data[0][20], data[0][22]) != ("Sample type category", "Item ID", "Highest XRF reading"):
        raise ValueError("Unexpected workbook columns")
    ids = Counter(str(r[20]).strip().casefold() for r in data)
    rows = {}
    for number, row in enumerate(data, 1):
        if row[13] != category or row[0] not in areas:
            continue
        item = row[20]
        if not item or ids[item.strip().casefold()] != 1:
            raise ValueError(f"Missing or ambiguous item ID at row {number}")
        values = [v for v in row[25::2] if v is not None]
        if values and (len(values) != row[21] or max(values) != row[22]):
            raise ValueError(f"Reading mismatch at row {number}")
        area = areas[row[0]]
        rows[number] = dict(item_id=item, country=area.split(" - ")[0], area=area, city=row[1],
                            category="Paints", description=row[14], measurements=row[21],
                            highest_xrf_ppm=row[22], individual_readings="available" if values else "not supplied",
                            collection_period="September 2022–May 2023", sheet="Data", source_row=number,
                            source_url=SOURCE)
    with ZipFile(path) as archive:
        strings = ["".join(s.itertext()) for s in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        codes = list(xml_rows(archive, 2, strings))
        names = {r["F"]: r["G"] for _, r in codes if r.get("G") in AREAS}
        if not any(r.get("B") == "9" and r.get("C") == "Paints" for _, r in codes):
            raise ValueError("Category code mismatch")
        checked = set()
        for n, cells in xml_rows(archive, 1, strings):
            if cells.get("N") != "9" or cells.get("A") not in names:
                continue
            record = rows[n]
            if ((cells["U"], names[cells["A"]], cells["B"], cells["O"], int(cells["V"]), float(cells["W"]))
                    != (record["item_id"], record["area"], record["city"], record["description"],
                        record["measurements"], record["highest_xrf_ppm"])):
                raise ValueError(f"Second reading differs at row {n}")
            # Strip trailing padding in wrapped Excel text only after checking exact cells.
            record["description"] = "\n".join(line.rstrip() for line in record["description"].split("\n"))
            record["excel_raw"] = cells["W"]
            checked.add(n)
        if checked != set(rows):
            raise ValueError("Independent selection differs")
    return list(rows.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    rows = extract(parser.parse_args().workbook)
    write_csv(DATA / "screening.csv", list(rows[0]), rows)
    print(f"{len(rows)} distinct XRF items, both passes agree")
