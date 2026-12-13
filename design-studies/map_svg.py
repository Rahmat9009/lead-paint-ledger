"""Country map for the design studies, built from the live site's map.

Reads the Natural Earth 1:110m paths and marker positions from
pipeline/explore_atlas.html (read only) and re-emits them with hooks each
direction can style: .land for the base map, .country for the six ledger
countries, data-tier for the latest post-law share, and one link per country.
"""

from html import escape
from pathlib import Path
import re

import content as C

ATLAS = Path(__file__).resolve().parent.parent / "pipeline" / "explore_atlas.html"


def _parse():
    svg = ATLAS.read_text(encoding="utf-8")
    groups = {}
    for m in re.finditer(r'<g[^>]*data-country="([^"]+)"[^>]*>(.*?)</g>', svg, re.S):
        body = m.group(2)
        line = re.search(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"', body).groups()
        groups[m.group(1)] = {
            "paths": re.findall(r'<path d="([^"]+)"', body),
            "dot": (float(line[0]), float(line[1])),
            "label": (float(line[2]), float(line[3])),
        }
    base = re.sub(r'<g[^>]*data-country=.*?</g>', "", svg, flags=re.S)
    land = re.findall(r'<path d="([^"]+)"', base)
    return land, groups


LAND, GROUPS = _parse()


def tier(country):
    latest = country[5]
    if not latest:
        return "none"
    share = C.pct(latest[1], latest[2])
    return "low" if share < 25 else "mid" if share < 60 else "high"


def value_text(country):
    latest = country[5]
    if not latest:
        return "no post-law study"
    return f"{C.pct(latest[1], latest[2])}% in {latest[0]}"


def map_svg(*, cls="", title="Map of the six countries in this ledger", view="0 0 856 374",
            only=None, labels=True, values=True):
    """Return an inline SVG. Each country links to its timeline on the live site."""
    land = "".join(f'<path d="{d}"/>' for d in LAND)
    countries = []
    for c in C.COUNTRIES:
        name = c[0]
        if only and name not in only:
            continue
        g = GROUPS[name]
        paths = "".join(f'<path d="{d}"/>' for d in g["paths"])
        (dx, dy), (lx, ly) = g["dot"], g["label"]
        label = ""
        if labels:
            second = f'<tspan x="{lx}" dy="1.15em" class="v">{escape(value_text(c))}</tspan>' if values else ""
            label = f'<line x1="{dx}" y1="{dy}" x2="{lx}" y2="{ly}"/><text x="{lx}" y="{ly}" text-anchor="middle">{escape(name)}{second}</text>'
        aria = f"{name}: household standard {c[1]} ppm, effective {c[2]}; latest post-law study: {value_text(c)}"
        href = C.DOCS + "index.html#" + C.country_slug(name)
        shape = (f'<g class="country" data-tier="{tier(c)}" data-country="{escape(name)}">{paths}'
                 f'<circle cx="{dx}" cy="{dy}" r="5"/>{label}</g>')
        if only:  # insets are pictures, not controls
            countries.append(shape)
        else:
            countries.append(f'<a href="{escape(href)}" aria-label="{escape(aria)}" data-map-country="{escape(name)}">{shape}</a>')
    role = "img" if only else "group"
    return (f'<svg class="map {cls}" viewBox="{view}" role="{role}" aria-label="{escape(title)}" '
            f'xmlns="http://www.w3.org/2000/svg"><g class="land">{land}</g>{"".join(countries)}</svg>')


MAP_NOTE = "Shade shows the share of samples above applicable limits in each country’s latest post-law study. Select a country to open its timeline on the live site."
