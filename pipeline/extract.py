"""Extract the selected PDF tables without inferring undisclosed identities."""
import argparse
from hashlib import sha256
import json
import re

import pymupdf
import pdfplumber

from pipeline.common import DATA, read_csv, EXTRACTED, HOUSEHOLD, SOURCES, write_csv

FIELDS = (
    "report_id country sample_code source_page brand_raw manufacturer_raw colour lead_ppm_raw "
    "city paint_type paint_type_raw lab purchase_raw manufacture_raw label_claim extraction_method source_cells "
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


PDF_FILES = {
    "philippines-2023": "philippines_ecowaste_compliance_monitoring_paint_report_october_2023-2_0.pdf",
    "bangladesh-2021": "ipen-2021-lead-paint-esdo_v1_2aq-en_0.pdf",
    "bangladesh-2015": "bangladesh-2015leadpaint_0.pdf",
    "sri-lanka-2021": "2021_lead_report_cej_oki_joint_study_0.pdf",
    "philippines-2022-spray": "lead_paint_report_0.pdf",
}

PH2023_TYPES = {
    # Section 3.3 (p. 19) & Section 3.6 (p. 20) classify the 46 samples into 4 categories:
    # 9 decorative, 6 anticorrosive, 14 spray, 17 industrial.
    **{f"PH-{n:02d}": HOUSEHOLD for n in (5, 6, 8, 14, 16, 18, 19, 20, 29)},
    **{f"PH-{n:02d}": "anticorrosive" for n in (4, 7, 11, 12, 17, 31)},
    **{f"PH-{n:02d}": "spray" for n in range(33, 47)},
    **{f"PH-{n:02d}": "industrial" for n in (1, 2, 3, 9, 10, 13, 15, 21, 22, 23, 24, 25, 26, 27, 28, 30, 32)},
}


def join_wrapped(text):
    """Join wrapped words across lines inside narrow PDF cells."""
    lines = [part.strip() for part in text.splitlines() if part.strip()]
    out = ""
    for part in lines:
        first_word = part.split(" ", 1)[0]
        if not out:
            out = part
        elif out.endswith("-"):
            out = out + part
        elif first_word in {"d", "e", "ed"} and out[-1].isalpha():
            out = out + part
        else:
            out = out + " " + part
    return re.sub(r"\s+", " ", out).strip()


def philippines_2023(document):
    context = {}
    for page_num in (25, 26, 27):
        for table in document[page_num - 1].find_tables().tables:
            for row in table.extract():
                cells = [cell or "" for cell in row]
                code = cells[0].strip()
                if re.fullmatch(r"PH-\d+", code):
                    # Page 25 has extra empty columns from merged headers; normalize to non-empty slots
                    if page_num == 25:
                        mfg, purchase = cells[5], cells[9]
                    else:
                        mfg, purchase = cells[5], cells[7]
                    context[code] = (page_num, cells, join_wrapped(mfg), join_wrapped(purchase))
    raw_rows = []
    for page_num in (28, 29, 30, 31):
        for table in document[page_num - 1].find_tables().tables:
            if page_num == 31 and table.col_count != 7:
                continue
            for row in table.extract():
                cells = [cell or "" for cell in row]
                code = cells[0].strip()
                if re.fullmatch(r"PH-\d+", code):
                    raw_rows.append([page_num, cells])
                elif not code and cells[1].strip().startswith("(") and raw_rows:
                    # Continuation line for PH-10's parenthetical paint description on p. 29
                    raw_rows[-1][1][1] = raw_rows[-1][1][1] + "\n" + cells[1]
    for page_num, cells in raw_rows:
        code = cells[0].strip()
        brand = join_wrapped(cells[1])
        colour = join_wrapped(cells[2])
        ppm = join_wrapped(cells[3])
        claim = join_wrapped(cells[6])
        ctx_page, ctx_row, mfg, purchase = context.pop(code)
        yield record(
            page_num, cells, code, colour, ppm, country="Philippines", brand_raw=brand,
            paint_type=PH2023_TYPES[code],
            manufacture_raw="" if mfg == "NA" else mfg,
            purchase_raw="" if purchase in {"NA", "2023"} else purchase,
            label_claim=claim, context_page=ctx_page,
            context_cells=json.dumps(ctx_row, ensure_ascii=False),
        )
    if context:
        raise ValueError(f"Unmatched purchase records: {context.keys()}")


def bangladesh_2021(document):
    paint_types = {"D": HOUSEHOLD, "A": "anticorrosive", "I": "industrial"}
    columns = (35, 73, 115, 140, 175, 226, 271, 320, 380)
    for page_num in (29, 30, 31):
        page = document[page_num - 1]
        words = [w for w in page.get_text("words") if w[1] < 575]
        anchors = sorted(w[1] for w in words if w[0] < 73 and re.fullmatch(r"BGD-\d+", w[4]))
        for top, bottom in zip(anchors, anchors[1:] + [575]):
            row = []
            for a, b in zip(columns, columns[1:]):
                items = sorted(
                    (w for w in words if top - 1.5 <= w[1] < bottom - 1.5 and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            code, brand, ptype, colour, mfg, _, claim, ppm = row
            if re.fullmatch(r"BGD-\d+", code):
                yield record(
                    page_num, row, code, colour, ppm, country="Bangladesh", brand_raw=brand,
                    city="Dhaka", paint_type=paint_types[ptype],
                    manufacture_raw="" if mfg == "Not Given" else mfg,
                    label_claim=claim,
                )


def bangladesh_2015(document):
    a1_cols = (70, 125, 165, 200, 238, 308, 353, 408, 455, 530)
    a2_cols = (70, 125, 198, 248, 308, 370, 440, 530)
    context = {}
    for page_num in (25, 26, 27):
        page = document[page_num - 1]
        words = [w for w in page.get_text("words") if w[1] < 730]
        anchors = sorted(w[1] for w in words if 70 <= w[0] < 125 and re.fullmatch(r"BGD-\d+", w[4]))
        for top, bottom in zip(anchors, anchors[1:] + [anchors[-1] + 24]):
            row = []
            for a, b in zip(a1_cols, a1_cols[1:]):
                items = sorted(
                    (w for w in words if top - 10 <= w[1] < bottom - 6 and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            code = row[0].strip()
            if re.fullmatch(r"BGD-\d+", code):
                mfg = "" if re.fullmatch(r"[-–—\s]*", row[5]) else row[5].strip()
                purchase = "" if re.fullmatch(r"[-–—\s]*", row[7]) else row[7].strip()
                context[code] = (page_num, row, mfg, purchase)
    for page_num in (28, 29):
        page = document[page_num - 1]
        max_y = 720 if page_num == 28 else 585
        words = [w for w in page.get_text("words") if w[1] < max_y]
        anchors = sorted(w[1] for w in words if 70 <= w[0] < 125 and re.fullmatch(r"BGD-\d+", w[4]))
        bounds = [anchors[0] - 8] + [(a + b) / 2 for a, b in zip(anchors, anchors[1:])] + [min(anchors[-1] + 14, max_y)]
        for top, bottom in zip(bounds, bounds[1:]):
            row = []
            for a, b in zip(a2_cols, a2_cols[1:]):
                items = sorted(
                    (w for w in words if top <= w[1] < bottom and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            code, brand, colour, ppm, _, _, claim = row
            if re.fullmatch(r"BGD-\d+", code):
                ctx = context.pop(code, None)
                ctx_page, ctx_row, mfg, purchase = ctx if ctx else ("", [], "", "")
                yield record(
                    page_num, row, code, colour, ppm, country="Bangladesh", brand_raw=brand,
                    manufacture_raw=mfg, purchase_raw=purchase,
                    label_claim="" if re.fullmatch(r"[-–—\s]*", claim) else claim,
                    context_page=ctx_page,
                    context_cells=json.dumps(ctx_row, ensure_ascii=False) if ctx_row else "",
                )


SRI_LANKA_2021_ROWS = [
    # Transcribed from rendered Annex 3 images (pp. 17-18); verified against report totals (n=37, >90=5, >600=1, max=700, avg=47.11 -> 47 ppm).
    (17, "SL21-01", "ASIAN PAINTS (Lanka) LIMITED", "Asian paints", "Enamel", "Poppy", "16.12.2019", "A119120001", "", "21"),
    (17, "SL21-02", "Causeway Paints Lanka (pvt) Ltd", "Causeway - Kenlux", "Enamel", "Post office Red", "07.11.2019", "106382997", "Pb safe", "12"),
    (17, "SL21-03", "Lanka Paint Solutions (Pvt) Ltd", "Evershine", "Enamel", "Saffron", "20.08.2020", "Bx.0032", "Pb <600mg/kg", "12"),
    (17, "SL21-04", "Lanka Paint Solutions (Pvt) Ltd", "Evershine", "Enamel", "White", "22.07.2020", "Bx.0124", "Pb <600mg/kg", "11"),
    (17, "SL21-05", "Macksons paints Worldwide", "Micron", "Enamel", "Golden Brown", "07.07.2020", "Bx.EE37927-1", "Max Pb 600mg/ltr", "12"),
    (17, "SL21-06", "Peacock Enterprises (pvt) Ltd", "Bergo", "Floor paint", "Oxide red", "05.04.2019", "", "", "10"),
    (17, "SL21-07", "Nippon paint Lanka (pvt) Ltd", "Nippolac", "Enamel", "Bright green", "31.01.2020", "1101590261", "Pb Safe", "12"),
    (17, "SL21-08", "Industrial Asphalts (Ceylon) PLC", "Britex", "Anti-corrosive", "Red", "19.09.2020", "00070-05R", "Pb Safe", "700"),
    (17, "SL21-09", "Royal paints Lanka (Pvt) Ltd", "Royal paint", "Enamel", "Post office red", "07.11.2018", "18107894", "Pb < 90mg/kg", "64"),
    (17, "SL21-10", "ASH chem Industries", "ASH", "Varnish", "Mahogany", "01.07.2020", "", "Pb free", "34"),
    (17, "SL21-11", "Nimro Paint Industries (pvt) Ltd", "Nimlac", "Enamel", "Navy blue", "06.08.2020", "281", "", "12"),
    (17, "SL21-12", "Lionx Paints", "Colormax", "Lacquer", "Yellow", "", "2", "", "11"),
    (17, "SL21-13", "Mayura Colour Paint Lanka (pvt) Ltd", "Multico", "Enamel", "Flame orange", "8.2014", "140808", "Pb Safe", "12"),
    (17, "SL21-14", "Kansai paints Lanka (pvt) Ltd", "Kansai paint", "Enamel", "Post office red", "12.08.2018", "19081944", "No Add Pb", "16"),
    (17, "SL21-15", "Superchem Chemicals", "Hailco", "Floor paint", "Red", "15.02.2020", "1036", "Pb free", "12"),
    (17, "SL21-16", "Colourlac Paints", "Colourlac", "Floor paint", "Red", "03.03.2020", "614", "No add Pb", "12"),
    (17, "SL21-17", "Semax Chemical Industries", "Seimax", "Lacquer", "Blue", "05.05.2020", "00-2", "", "110"),
    (17, "SL21-18", "Nature Paints & Chemical Industries", "Nature", "Enamel", "Black", "2.2020.", "80213", "Pb Free", "12"),
    (17, "SL21-19", "Lankem Ceylon PLC", "Rolac", "Enamel", "Black", "15.02.2016", "G.0000243268", "", "59"),
    (17, "SL21-20", "Berlux Paints (pvt) Ltd", "Berlux", "Enamel", "Red", "7.2020.", "FG.27XX4091", "Pb Free", "12"),
    (17, "SL21-21", "Sarathchandra Chemicals (pvt) Ltd", "Deltex", "Lacquer", "Red", "19.08.2020", "2034031", "Pb <20 mg/kg", "12"),
    (17, "SL21-22", "Macksons paints Worldwide", "Mitsuko", "Auto paint", "Red", "25.01.2020", "AG5695-1", "Mx Pb < 600mg/kg", "12"),
    (17, "SL21-23", "Paints & General Industries Limited", "Duco", "Auto paint", "Green", "01.04.2020", "Bx.003NRP/0620", "No Add Pb", "12"),
    (17, "SL21-24", "Enico Chemical Industries (Pvt) Ltd", "Enico", "Anti-corrosive", "Black", "26.12.2020", "649", "", "12"),
    (17, "SL21-25", "Purelac Coatings (Pvt) Ltd", "Purelac", "Anti-corrosive", "Black", "16.10.2020", "20201040", "", "16"),
    (17, "SL21-26", "Nippon Paint Lanka (Pvt) Ltd", "Nippolac", "Anti-corrosive", "Black", "23.06.2020", "1101596825", "T. Pb <90 ppm", "12"),
    (17, "SL21-27", "Universal Paints Industries (Pvt) Ltd", "Microglaze", "Floor Paint", "Red", "04.101.2020", "593", "No add Pb, Hg", "10"),
    (17, "SL21-28", "Universal Paints Industries (Pvt) Ltd", "Paint Master", "Anti-corrosive", "Black", "12.02.2020", "595", "No add Pb, Hg", "12"),
    (17, "SL21-29", "Causeway Paints Lanka (Pvt) Ltd", "Kenlux", "Anti-corrosive", "Red", "28.12.2017", "304663(3)", "Pb safe", "12"),
    (17, "SL21-30", "Silver Star", "Silver Star", "Lacquer", "yellow", "05.02.2018", "SSP9180205", "Pb free", "110"),
    (18, "SL21-31", "CAUSEWAY OAINTS LANKA (PVT)LTD", "Causeway", "Hammer Finish", "Lagoon", "6/25/2021", "107721219", "", "5"),
    (18, "SL21-32", "Macksons Paints Lanka (Pvt)Ltd", "Multilac", "Anti-Corrosive", "Red Oxide", "10/1/2018", "Ex. EE34848-1", "lead safe paint label & lead-free kids label", "227**"),
    (18, "SL21-33", "ROYAL PAINTS LANKA (PVT) LTD", "Royal", "Anti-Corrosive", "Black", "2/11/2021", "21022687", "no added lead & note: lead content below 600mg/kg", "113**"),
    (18, "SL21-34", "NIPPON PAINT LANKA (PVT) LTD", "Nippolac", "Lacquer", "Bright green", "6/13/2020", "BN£1595699", "", "5"),
    (18, "SL21-35", "UNIVERSAL PAINTS INDUSTRIES (PVT) LTD", "Universal paints", "Lacquer", "Blue", "3/3/2021", "CL083", "No added Lead", "5"),
    (18, "SL21-36", "Macksons Paints Lanka (Pvt) Ltd", "Multilac", "Lacquer", "Blue", "Jun-16", "Bx. 368", "", "5"),
    (18, "SL21-37", "Macksons Paints Lanka (Pvt) Ltd", "Multilac", "Roofing Paint (solvent base)", "Tile Red", "10/7/2021", "Bx. EE 32410-1", "lead safe paint label & lead-free kids label & note: max. lead content <600mg", "5"),
]


def sri_lanka_2021(document):
    del document
    type_map = {
        "enamel": "enamel",
        "floor paint": "floor paint",
        "anti-corrosive": "anticorrosive",
        "lacquer": "lacquer",
        "auto paint": "auto paint",
        "varnish": "varnish",
        "hammer finish": "hammer finish",
        "roofing paint (solvent base)": "roofing paint",
    }
    p18_footnote = "** Although these are above 90 mg/kg, for anti-corrosive paints, Sri Lankan permissible level is 600 mg/kg"
    for page_num, code, maker, brand, ptype, colour, mfg, batch, claim, ppm in SRI_LANKA_2021_ROWS:
        cells = [maker, brand, ptype, colour, mfg, batch, claim, ppm]
        lab = "SGS Galson Laboratories (USA)" if page_num == 17 else "SGS Lanka (Pvt) Ltd"
        extra = {}
        if code in {"SL21-32", "SL21-33"}:
            extra["context_page"] = 18
            extra["context_cells"] = json.dumps([p18_footnote], ensure_ascii=False)
        yield record(
            page_num, cells, code, colour, ppm, country="Sri Lanka", brand_raw=brand,
            manufacturer_raw=maker, paint_type=type_map[ptype.lower()], paint_type_raw=ptype,
            lab=lab, manufacture_raw=mfg, label_claim=claim, extraction_method="image",
            **extra,
        )


def philippines_2022_spray(document):
    cols = (70, 108, 244, 326, 394, 520)
    for page_num in range(13, 24):
        page = document[page_num - 1]
        min_y = 220 if page_num == 13 else 175
        max_y = 515 if page_num == 23 else 745
        words = [w for w in page.get_text("words") if min_y <= w[1] < max_y]
        anchors = sorted(w[1] for w in words if 70 <= w[0] < 108 and w[4].isdecimal())
        bounds = (
            [max(min_y, anchors[0] - 25)]
            + [(a + b) / 2 for a, b in zip(anchors, anchors[1:])]
            + [min(anchors[-1] + 25, max_y)]
        )
        for top, bottom in zip(bounds, bounds[1:]):
            row = []
            for a, b in zip(cols, cols[1:]):
                items = sorted(
                    (w for w in words if top <= w[1] < bottom and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            rank, brand, _, colour, ppm = row
            if rank.isdecimal():
                yield record(
                    page_num, row, f"S{int(rank):02d}", colour, ppm,
                    country="Philippines", brand_raw=brand, paint_type="spray",
                )


def india_2013(document):
    cols1 = (52, 95, 144, 187, 229, 261, 333, 379, 520)
    cols2 = (52, 95, 145, 200, 260, 318, 378, 520)
    context = {}
    for page_num in range(32, 42):
        page = document[page_num - 1]
        words = [w for w in page.get_text("words") if 80 < w[1] < 598]
        anchors = sorted(set(round(w[1], 1) for w in words if 52 <= w[0] < 95 and re.fullmatch(r"IND-\d+", w[4])))
        for top, bottom in zip(anchors, anchors[1:] + [min(anchors[-1] + 18, 598)]):
            row = []
            for a, b in zip(cols1, cols1[1:]):
                items = sorted(
                    (w for w in words if top - 2 <= w[1] < bottom - 2 and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            code = row[0].strip()
            if re.fullmatch(r"IND-\d+", code):
                mfg = "" if row[5].strip() in {"-", "NA", ""} else row[5].strip()
                purchase = "" if row[6].strip() in {"-", "NA", ""} else row[6].strip()
                context[code] = (page_num, row, mfg, purchase)
    for page_num in range(42, 51):
        page = document[page_num - 1]
        max_y = 336 if page_num == 50 else 598
        words = [w for w in page.get_text("words") if 80 < w[1] < max_y]
        anchors = sorted(set(round(w[1], 1) for w in words if 52 <= w[0] < 95 and re.fullmatch(r"IND-\d+", w[4])))
        for top, bottom in zip(anchors, anchors[1:] + [min(anchors[-1] + 18, max_y)]):
            row = []
            for a, b in zip(cols2, cols2[1:]):
                items = sorted(
                    (w for w in words if top - 2 <= w[1] < bottom - 2 and a <= w[0] < b),
                    key=lambda w: (round(w[1]), w[0]),
                )
                row.append(" ".join(w[4] for w in items))
            code, brand, colour, ppm, _, _, claim = row
            if re.fullmatch(r"IND-\d+", code):
                ctx_page, ctx_row, mfg, purchase = context.pop(code)
                yield record(
                    page_num, row, code, colour, ppm, country="India", brand_raw=brand,
                    manufacture_raw=mfg, purchase_raw=purchase, label_claim=claim,
                    context_page=ctx_page, context_cells=json.dumps(ctx_row, ensure_ascii=False),
                )
    if context:
        raise ValueError(f"Unmatched purchase records: {context.keys()}")


def india_2019(document):
    page = document[19]
    cols = (54, 80, 132, 205, 272, 326, 395, 480)
    words = [w for w in page.get_text("words") if 242 <= w[1] < 570]
    anchors = sorted(set(round(w[1], 1) for w in words if 54 <= w[0] < 80 and w[4].isdecimal()))
    for top, bottom in zip(anchors, anchors[1:] + [anchors[-1] + 18]):
        row = []
        for a, b in zip(cols, cols[1:]):
            items = sorted(
                (w for w in words if top - 2 <= w[1] < bottom - 2 and a <= w[0] < b),
                key=lambda w: (round(w[1]), w[0]),
            )
            row.append(" ".join(w[4] for w in items))
        sn, code, state, colour, mfg_year, claim, ppm = row
        if sn.isdecimal():
            city = "" if state.lower().startswith("repeat") else state
            yield record(
                20, row, re.sub(r"\s+", "", code), colour, ppm, country="India",
                city=city, manufacture_raw=mfg_year, label_claim=claim,
            )


def india_2017(document):
    page = document[12]
    cols = (175, 215, 295, 365, 450)
    words = [w for w in page.get_text("words") if 105 <= w[1] < 342]
    anchors = sorted(set(round(w[1], 1) for w in words if 175 <= w[0] < 215 and w[4].isdecimal()))
    for top, bottom in zip(anchors, anchors[1:] + [342]):
        row = []
        for a, b in zip(cols, cols[1:]):
            items = sorted(
                (w for w in words if top - 2 <= w[1] < bottom - 2 and a <= w[0] < b),
                key=lambda w: (round(w[1]), w[0]),
            )
            row.append(" ".join(w[4] for w in items))
        sn, code, ppm, colour = row
        if sn.isdecimal():
            yield record(
                13, row, re.sub(r"\s+", "", code), colour, ppm,
                country="India", city="Delhi-NCR",
            )


def india_2007(document):
    context = {}
    for page_num in (26, 27, 28):
        for table in document[page_num - 1].find_tables().tables:
            for row in table.extract():
                cells = [(cell or "").strip() for cell in row]
                if cells and cells[0].isdecimal():
                    context[cells[0]] = (page_num, cells)
    for page_num, cols in ((29, 4), (30, 6)):
        for table in document[page_num - 1].find_tables().tables:
            if table.col_count != cols:
                continue
            for row in table.extract():
                cells = [(cell or "").strip() for cell in row]
                if not cells or not cells[0].isdecimal():
                    continue
                code = cells[0]
                ctx_page, ctx = context.pop(code, ("", [""] * 7))
                brand_letter = ctx[1] if len(ctx) > 1 else ""
                colour = ctx[3] if len(ctx) > 3 else ""
                mfg = ctx[4] if len(ctx) > 4 else ""
                city = ctx[5] if len(ctx) > 5 else ""
                claim = ctx[6] if len(ctx) > 6 else ""
                if cols == 4:
                    ppm = cells[2]
                    paint_type = "water-based"
                else:
                    brand_letter = brand_letter or cells[1]
                    colour = cells[3] or colour
                    ppm = cells[4]
                    paint_type = HOUSEHOLD
                brand = f"Brand type {brand_letter}" if brand_letter else ""
                yield record(
                    page_num, cells, f"S{int(code):02d}", colour, ppm, country="India",
                    brand_raw=brand, city=city, paint_type=paint_type,
                    manufacture_raw=mfg, label_claim=claim,
                    context_page=ctx_page,
                    context_cells=json.dumps(ctx, ensure_ascii=False) if ctx_page else "",
                )


def bangladesh_2025(document):
    """Section 6.3.3 only. The preceding highlights have five columns."""
    pages = range(57, 60)
    def compact(row):
        return tuple(" ".join(cell.split()) for cell in row)

    primary = [(p, compact(r)) for p, r in tables(document, pages, 4) if r[0] != "Brand"]
    with pdfplumber.open(document.name) as pdf:
        check = [(p, compact(r)) for p in pages for table in pdf.pages[p-1].extract_tables()
                 for r in table if len(r) == 4 and r[0] != "Brand"]
    if primary != check or len(primary) != 68 or len({r for p, r in primary}) != 68:
        raise ValueError("ESDO table extraction or duplicate check failed")
    for serial, (page, cells) in enumerate(primary, 1):
        brand, category, colour, ppm = cells
        # No IDs printed. The stable key is the ordinal within section 6.3.3.
        kind = "spray" if category.startswith("Spray") else "oil/solvent"
        yield record(page, cells, f"SEC633-{serial:02d}", colour, ppm, country="Bangladesh",
                     brand_raw=brand, paint_type_raw=category, paint_type=kind)


def indonesia_2021(document):
    """Replay reviewed image transcription only for the exact Table 10 edition."""
    digest = sha256((SOURCES / "indonesia-2021.pdf").read_bytes()).hexdigest()
    if len(document) != 56 or digest != "bd7522ac03e6b3831b227610c323339c6c5043989bd6ad6011c52a43804f7aa9":
        raise ValueError("Recheck Annex 3 against this edition")
    rows = read_csv(DATA / "reviewed" / "indonesia-2021.csv")
    if len(rows) != 101:
        raise ValueError("Incomplete Table 10")
    for serial, r in enumerate(rows, 1):
        page = next(p for p, end in enumerate((22, 46, 67, 91, 101), 44) if serial <= end)
        if r["serial"] != str(serial) or r["source_page"] != str(page):
            raise ValueError(f"Table 10 row misplaced at {serial}")
        yield record(page, list(r.values())[1:], r["sample_code"], r["colour"], r["lead_ppm_raw"],
                     brand_raw=r["brand_raw"], country="Indonesia", manufacturer_raw=r["manufacturer_raw"],
                     manufacture_raw=r["manufacture_raw"], batch_raw=r["batch_raw"], label_claim=r["label_claim"],
                     paint_type_raw="Solvent-Based Paints", extraction_method="image")


PARSERS = {
    "bangladesh-2025": bangladesh_2025,
    "indonesia-2021": indonesia_2021,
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
    "philippines-2023": philippines_2023,
    "bangladesh-2021": bangladesh_2021,
    "bangladesh-2015": bangladesh_2015,
    "sri-lanka-2021": sri_lanka_2021,
    "philippines-2022-spray": philippines_2022_spray,
    "india-2013": india_2013,
    "india-2019": india_2019,
    "india-2017": india_2017,
    "india-2007": india_2007,
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reports", nargs="*", help="Report IDs, defaulting to all extractors")
    args = cli.parse_args()
    for name in args.reports or PARSERS:
        pdf_name = PDF_FILES.get(name, f"{name}.pdf")
        with pymupdf.open(SOURCES / pdf_name) as document:
            rows = [dict(row, report_id=name) for row in PARSERS[name](document)]
        codes = [re.sub(r"\s+", "", row["sample_code"]).upper() for row in rows]
        if not codes or len(codes) != len(set(codes)):
            raise ValueError(f"{name}: empty extraction or duplicate sample ID")
        fields = FIELDS + (["batch_raw"] if name == "indonesia-2021" else [])
        write_csv(EXTRACTED / f"{name}.csv", fields, rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
