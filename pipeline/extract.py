"""Extract the selected PDF tables without inferring undisclosed identities."""
import argparse
import json
import re

import pymupdf

from pipeline.common import EXTRACTED, HOUSEHOLD, SOURCES, write_csv

FIELDS = (
    "report_id country sample_code source_page brand_raw manufacturer_raw colour lead_ppm_raw "
    "city paint_type purchase_raw manufacture_raw label_claim extraction_method source_cells "
    "context_page context_cells"
).split()


def record(page, row, code, colour, ppm, **fields):
    return {
        "sample_code": code, "source_page": page, "colour": colour, "lead_ppm_raw": ppm,
        "paint_type": HOUSEHOLD, "extraction_method": "pdf-text",
        "source_cells": json.dumps(row, ensure_ascii=False), **fields,
    }


def tables(document, pages, columns):
    for number in pages:
        for table in document[number - 1].find_tables().tables:
            if table.col_count == columns:
                for row in table.extract():
                    yield number, [cell or "" for cell in row]


def open_tables(document, pages):
    """Read rulings where the body has horizontal rules and the header defines columns."""
    for number in pages:
        page = document[number - 1]
        header = next(t for t in page.find_tables().tables if t.row_count == 1)
        left, _, right, start = header.bbox
        columns = [(cell[0], cell[2]) for cell in header.rows[0].cells]
        edges = {round(start, 2)}
        for drawing in page.get_drawings():
            for kind, *points in drawing["items"]:
                if kind == "l":
                    a, b = points
                    if abs(a.y - b.y) < .01 and abs(min(a.x, b.x) - left) < .2 and a.y >= start:
                        edges.add(round(a.y, 2))
        levels = sorted(edges)
        words = page.get_text("words", clip=pymupdf.Rect(left, start, right, levels[-1]))
        for top, bottom in zip(levels, levels[1:]):
            cells = []
            for x0, x1 in columns:
                cell = [w for w in words if x0 <= (w[0] + w[2]) / 2 < x1 and top <= (w[1] + w[3]) / 2 < bottom]
                lines = {}
                for word in sorted(cell, key=lambda w: (round((w[1] + w[3]) / 2), w[0])):
                    lines.setdefault(round((word[1] + word[3]) / 2), []).append(word[4])
                cells.append("\n".join(" ".join(line) for line in lines.values()))
            if any(cells):
                yield number, cells


def india_2015(document):
    context = {row[0]: (page, row) for page, row in open_tables(document, range(22, 26))}
    for page, row in open_tables(document, range(26, 29)):
        code, colour, ppm, _, _, label = row
        if re.fullmatch(r"IND-\d+", code):
            context_page, other = context[code]
            yield record(page, row, code, colour, ppm, country="India", purchase_raw=other[5],
                         manufacture_raw=other[4], label_claim=label, context_page=context_page,
                         context_cells=json.dumps(other, ensure_ascii=False))


def india_2018(document):
    for page, row in open_tables(document, (23, 24)):
        _, code, claim, brand, manufactured, location, colour, ppm = row
        if re.fullmatch(r"TL-\d+", code):
            yield record(page, row, code, colour, ppm, country="India", brand_raw=brand,
                         city=location, manufacture_raw=manufactured, label_claim=claim)


def india_2020(document):
    for page, row in tables(document, (13, 14, 15), 8):
        code, brand, maker, manufactured, location, colour, claim, ppm = row
        if re.fullmatch(r"TL-\s*\d+", code, re.I):
            yield record(page, row, code, colour, ppm, country="India", brand_raw=brand,
                         manufacturer_raw=maker, city=location, manufacture_raw=manufactured,
                         label_claim=claim)


def sri_lanka_2015(document):
    context = {row[0]: (page, row) for page, row in tables(document, (27, 28, 29), 7)
               if row[0].startswith("SRL-")}
    for page, row in tables(document, (30, 31), 6):
        code, colour, ppm, _, _, claim = row
        if code.startswith("SRL-"):
            context_page, other = context.pop(code)
            yield record(page, row, code, colour, ppm, country="Sri Lanka", purchase_raw=other[5],
                         manufacture_raw=other[4], label_claim=claim, context_page=context_page,
                         context_cells=json.dumps(other, ensure_ascii=False))
    for code, (page, row) in context.items():
        yield record(page, row, code, row[1], "", country="Sri Lanka",
                     purchase_raw=row[5], manufacture_raw=row[4])


def global_2009(document):
    for page, row in tables(document, (14,), 9):
        code, brand, location, _, _, paint, colour, ppm, _ = row
        if re.fullmatch(r"SRL\s+\d+", code):
            paint_type = {
                "enamel": HOUSEHOLD, "emulsion": "water-based",
                "plastic": "water-based",
            }.get(paint.lower(), paint.lower())
            yield record(page, row, code, colour, ppm, country="Sri Lanka", brand_raw=brand,
                         city=location, paint_type=paint_type)


def comparison_key(country, brand, colour):
    return country, " ".join(brand.rstrip(" #*").split()).lower(), " ".join(colour.split()).lower()


def south_asia_2011(document):
    details = {}
    for page, row in tables(document, (28, 29), 8):
        code, brand, colour, manufacturer, _, manufacture, city, _ = row
        if code.isdecimal():
            if manufacturer:
                maker = manufacturer
            country = {"Delhi": "India", "Kathmandu": "Nepal", "Dhaka": "Bangladesh"}[city]
            key = comparison_key(country, brand, colour)
            if key in details:
                raise ValueError(f"Ambiguous purchase record {key}")
            details[key] = (page, row, maker, manufacture, city)
    for page, row in tables(document, (31, 32, 33), 7):
        code, brand, colour, country, ppm, _, _ = row
        if code.isdecimal() and country in {"India", "Nepal", "Bangladesh"}:
            key = comparison_key(country, brand, colour)
            context_page, context_row, maker, manufactured, city = details.pop(key)
            yield record(page, row, code, colour, ppm, country=country, brand_raw=brand,
                         manufacturer_raw=maker, manufacture_raw=manufactured, city=city,
                         context_page=context_page, context_cells=json.dumps(context_row, ensure_ascii=False))
    if details:
        raise ValueError(f"Unmatched purchase records: {details.keys()}")


def nepal_2021(document):
    for page, row in tables(document, range(42, 47), 13):
        _, code, location, maker, brand, colour, _, _, manufactured, claim, _, ppm, _ = row
        if re.fullmatch(r"NPL\s*\d+", code):
            yield record(page, row, code, colour, ppm, country="Nepal", brand_raw=brand,
                         manufacturer_raw=maker, city=location, manufacture_raw=manufactured,
                         label_claim=f"Lead-free: {claim}" if claim else "")


def nepal_spray_2021(document):
    for page, row in open_tables(document, (26,)):
        code, city, maker, brand, colour, _, _, manufactured, _, claim, _, ppm = row
        if re.fullmatch(r"NPL\s*\d+", code):
            yield record(page, row, code, colour, ppm, country="Nepal", brand_raw=brand,
                         manufacturer_raw=maker, city=city, manufacture_raw=manufactured,
                         paint_type="spray", label_claim=f"Lead-related label: {claim}")


def india_2025(document):
    maker_by_brand = {re.sub(r"\s+", " ", row[2]): row[3]
                      for _, row in tables(document, (21,), 6) if row[0].isdecimal()}
    context = {row[0]: (page, row) for page, row in tables(document, range(28, 32), 9)
               if row[0].startswith("IND-")}
    for page, row in tables(document, range(31, 35), 7):
        code, brand, colour, ppm, _, _, claim = row
        if code.startswith("IND-"):
            context_page, other = context.pop(code)
            paint_type = "spray" if "spray" in brand.lower() else HOUSEHOLD
            yield record(page, row, code, colour, ppm, country="India", brand_raw=brand,
                         manufacturer_raw=maker_by_brand.get(re.sub(r"\s+", " ", brand), ""),
                         manufacture_raw=other[5], purchase_raw=other[7], label_claim=claim,
                         paint_type=paint_type, context_page=context_page,
                         context_cells=json.dumps(other, ensure_ascii=False))
    if context:
        raise ValueError(f"Unmatched purchase records: {context.keys()}")


def kenya_2017(document):
    for number in (30, 31, 32):
        page = document[number - 1]
        words = page.get_text("words")
        anchors = sorted(w[1] for w in words if w[0] < 80 and re.fullmatch(r"KEN-\d*", w[4]))
        x = (36, 85, 148, 187, 237, 277, 334, 390)
        for top, bottom in zip(anchors, anchors[1:] + [anchors[-1] + 30]):
            row = []
            for a, b in zip(x, x[1:]):
                items = sorted((w for w in words if top - .5 <= w[1] < bottom - .5 and a <= w[0] < b),
                               key=lambda w: (round(w[1]), w[0]))
                row.append(" ".join(w[4] for w in items))
            code, brand, colour, ppm, _, _, claim = row
            if re.fullmatch(r"KEN-\s*\d+", code):
                yield record(number, row, code, colour, ppm, country="Kenya", brand_raw=brand,
                             city="Nairobi", label_claim=claim)


def nepal_2010(document):
    for page, row in tables(document, (19,), 9):
        code, maker, brand, paint, ppm, colour, _, claim, _ = row
        if re.fullmatch(r"NP\d+", code):
            paint_type = {"Enamel": HOUSEHOLD, "Emulsion": "water-based"}.get(paint, paint)
            yield record(page, row, code, colour, ppm, country="Nepal", brand_raw=brand,
                         manufacturer_raw=maker, paint_type=paint_type, label_claim=claim)


def india_cse_2009(document):
    context = {}
    for number, columns, indices in ((24, 13, (6, 9, 11)), (25, 10, (6, 8, 9)), (26, 14, (7, 10, 12))):
        for page, row in tables(document, (number,), columns):
            if re.fullmatch(r"\d{3}", row[1]):
                fields = (6, 11, 13) if number == 26 and not row[0] else indices
                context[row[1]] = (page, row, [row[i] for i in fields])
    # Two rows cross missing PDF rulings on page 26. Read their metadata from the text layer.
    for cells in (
        ["25", "025", "Superlac", "Black", "200 mL", "Shalimar",
         "Shalimar Paints Ltd, 13, Camac Street, Kolkata - 700017", "SL0037", "Apr- 2008", ""],
        ["26", "028", "Apcolite", "Deep orange", "1 L", "Asian Paints",
         "Asian Paints Ltd., 6A, Shantinagar, Santacruz (E) Mumbai - 400055", "A 155", "Apr-09", "Purchased on May 2009"],
    ):
        context[cells[1]] = (26, cells, [cells[6], cells[8], cells[9]])
    for page, row in tables(document, (27,), 9):
        _, code, brand, colour, _, ppm, *_ = row
        if re.fullmatch(r"\d{3}", code):
            other_page, other, (maker, manufacture, label) = context.pop(code)
            later = "Purchased on" in label
            yield record(page, row, code, colour, ppm, country="India", brand_raw=brand,
                         manufacturer_raw=maker, city="Delhi", manufacture_raw=manufacture,
                         purchase_raw="May 2009" if later else "", label_claim="" if later else label,
                         context_page=other_page, context_cells=json.dumps(other, ensure_ascii=False))
    if context:
        raise ValueError(f"Unmatched purchase records: {context.keys()}")


PARSERS = {
    "global-2009": global_2009,
    "south-asia-2011": south_asia_2011,
    "india-2015": india_2015,
    "india-2018": india_2018,
    "india-2020": india_2020,
    "nepal-2021": nepal_2021,
    "sri-lanka-2015": sri_lanka_2015,
    "nepal-spray-2021": nepal_spray_2021,
    "india-2025": india_2025,
    "kenya-2017": kenya_2017,
    "nepal-2010": nepal_2010,
    "india-cse-2009": india_cse_2009,
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reports", nargs="*", help="Report IDs, defaulting to all extractors")
    args = cli.parse_args()
    for name in args.reports or PARSERS:
        with pymupdf.open(SOURCES / f"{name}.pdf") as document:
            rows = [dict(row, report_id=name) for row in PARSERS[name](document)]
        codes = [re.sub(r"\s+", "", row["sample_code"]).upper() for row in rows]
        if not codes or len(codes) != len(set(codes)):
            raise ValueError(f"{name}: empty extraction or duplicate sample ID")
        write_csv(EXTRACTED / f"{name}.csv", FIELDS, rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
