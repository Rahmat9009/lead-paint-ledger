"""Rebuild the inline regional map from Natural Earth Admin 0 (see README)."""
import csv
from html import escape
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# Anchor longitude/latitude and label centre in SVG units, on the original
# equirectangular grid (8 units per degree), extended east and south.
LABELS = {
    "Bangladesh": (90, 24, 648, 64),
    "India": (78, 21, 248, 164),
    "Indonesia": (114, -2, 620, 429),
    "Kenya": (37, 0, 139, 403),
    "Nepal": (84, 28, 332, 48),
    "Philippines": (121, 14, 810, 165),
    "Sri Lanka": (80.7, 7.5, 330, 295),
}


def polygons(feature):
    geo = feature["geometry"]
    parts = geo["coordinates"]
    if geo["type"] == "Polygon":
        parts = [parts]
    for rings in parts:
        if not any(24 <= x <= 148 and -21 <= y <= 42 for x, y in rings[0]):
            continue
        path = "".join("M" + " ".join(f"{(x-26)*8:.1f},{(40-y)*8:.1f}" for x, y in ring) + "Z"
                       for ring in rings)
        yield f'<path d="{path}"/>'


def draw(source):
    with (ROOT / "data/samples.csv").open(encoding="utf8") as f:
        countries = sorted({r["country"] for r in csv.DictReader(f)})
    land, selected = [], {}
    for item in json.loads(source.read_text("utf8"))["features"]:
        country = item["properties"]["ADMIN"]
        if country in countries:
            selected[country] = "".join(polygons(item))
        else:
            land.extend(polygons(item))
    layers = ['<svg viewBox="0 0 960 478" role="group" aria-label="Select a country on the map" '
              'xmlns="http://www.w3.org/2000/svg">',
              '<!-- Natural Earth 1:110m -->', '<g class="land" pointer-events="none" aria-hidden="true">',
              *land, '</g>']
    for country in countries:
        lon, lat, x, y = LABELS[country]
        assert selected[country], country
        a, b = (lon-26)*8, (40-lat)*8
        name = escape(country)
        w = len(country)*12+24
        layers.append(f'<g role="button" tabindex="0" aria-pressed="false" data-country="{name}" aria-label="{name}">'
                      f'{selected[country]}<line x1="{a}" y1="{b}" x2="{x}" y2="{y}"/>'
                      f'<circle cx="{a}" cy="{b}" r="6"/>'
                      f'<rect x="{x-w/2}" y="{y-34}" width="{w}" height="68" fill="transparent"/>'
                      f'<text x="{x}" y="{y}" dy=".35em" text-anchor="middle">{name}</text></g>')
    return "\n".join(layers + ["</svg>", ""])


if __name__ == "__main__":
    (ROOT / "pipeline/explore_atlas.html").write_text(draw(Path(sys.argv[1])), encoding="utf8", newline="\n")
