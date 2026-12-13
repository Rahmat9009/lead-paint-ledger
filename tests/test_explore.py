"""Consumer views must retain the full lab population and dated evidence."""
from html.parser import HTMLParser
from pathlib import Path

import pytest

from pipeline import explore, navigation
from pipeline.common import DATA, read_csv


class SiteIds(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.regions = set()
        self.fragments = set()
        self.feed(source.read_text(encoding="utf8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "g" and attrs.get("role") == "button":
            self.regions.add(attrs["data-country"])
        href = attrs.get("href", "")
        if "#" in href and not href.startswith("http"):
            self.fragments.add(tuple(href.split("#", 1)))


def test_routes_and_local_fragments():
    views = {f.name: SiteIds(f) for f in Path("docs").glob("*.html")}
    for name, page in views.items():
        assert len(page.ids) == len(set(page.ids)), name
        for path, target in page.fragments:
            assert target in views[path or name].ids, (name, path, target)
    countries = explore.countries(read_csv(DATA / "samples.csv"))
    assert sorted(views["index.html"].regions) == countries
    assert all(c.lower().replace(" ", "-") in views["comparisons.html"].ids for c in countries)


def test_examples_come_from_observed_samples():
    rows = read_csv(DATA / "samples.csv")
    for country in explore.countries(rows):
        example = explore.candidates(rows, country)[0]
        assert example["brand_status"] == "named" and example["lab_duplicate"] == "false"
        assert example["country"] == country and example["lead_ppm"]
        assert example["above_limit" if example["limit_in_force_ppm"] else "above_90"] == "true"
        assert example["source_url"] in explore.story(rows, country)
        assert not explore.candidates([dict(example, lab_duplicate="true")], country)
        assert not explore.candidates([dict(example, lead_ppm="")], country)
    assert explore.candidates(rows, "Philippines")[0]["sample_id"].endswith(":PH-36")
    assert explore.candidates(rows, "Indonesia")[0]["brand_raw"] == "Ftalit"


def test_home_finding_uses_dated_physical_samples():
    rows = read_csv(DATA / "samples.csv")
    physical = [s for s in rows if s["lab_duplicate"] != "true"]
    references = {r["report_id"]: r for r in read_csv(DATA / "validation.csv")}
    intro = explore.study_carousel(physical, references)
    assert intro in Path("docs/index.html").read_text(encoding="utf8")
    assert intro.count('class="finding"') == len(explore.countries(rows)) == 7
    assert "20 of 46" in intro and "At least 43% were over the limit of 90 parts per million (ppm)" in intro
    assert "report=philippines-2023" in intro and "26 inconclusive" in intro
    assert "68 of 161" in intro and "See 68 listed tests" in intro
    assert "101" in intro and "report=nepal-2021" in intro and "nepal-spray" not in intro
    for report in explore.FEATURED:
        cohort = [s for s in physical if s["report_id"] == report]
        finding = explore.finding(cohort, references[report])
        assert finding in intro
        assert "%%" not in finding
        total, above, _ = explore.study_counts(cohort, references[report])
        assert f"{round(100 * above / total)}%" in finding
        assert finding.count('<i class="high">') - 1 == sum(s["above_90"] == "true" for s in cohort)
        assert ("lead limit" in finding) == all(s["limit_in_force_ppm"] == "90" for s in cohort)
    example = next(row for row in rows if row["sample_id"] == "philippines-2023:PH-36")
    assert intro in explore.home(rows + [dict(example, lab_duplicate="true")], list(references.values()))
    assert "21 of 47" in explore.study_carousel(physical + [example], references)
    with pytest.raises(ValueError):
        explore.finding([dict(example, limit_in_force_ppm="")], {})


def test_every_page_uses_shared_identity():
    mark = Path("pipeline/mark.svg").read_text(encoding="utf8").strip()
    for page in Path("docs").rglob("*.html"):
        source = page.read_text(encoding="utf8")
        prefix = "../" if page.parent.name == "brands" else ""
        assert mark in source, page
        header = source.split("<header", 1)[1].split("</header>", 1)[0]
        footer = source.split("<footer", 1)[1].split("</footer>", 1)[0]
        assert header.count("<nav ") == 1
        assert 'aria-label="Lead Paint Ledger home"' in header
        group = header.split('<nav aria-label="Primary">', 1)[1].split("</nav>", 1)[0]
        primary, more = group.split('<details class="more">')
        assert primary.count("<a ") == len(navigation.PRIMARY)
        for item in navigation.PRIMARY:
            assert f'href="{prefix}{item.href}"' in primary and item.label in primary, page
        for item in navigation.MORE:
            assert item.link(prefix) in more, page
        for item in navigation.FOOTER:
            assert item.link(prefix) in footer, page
        for fmt in ("csv", "json"):
            assert f'href="{prefix}samples.{fmt}"' in footer, page
        for asset in ("style.css", "ledger.js", "favicon.svg"):
            assert f'"{prefix}{asset}"' in source, (page, asset)


def test_swatch_uncertainty_and_consistency():
    for name in ("", "Unknown", "Red / Blue", "Yellow and black", "R17"):
        assert not explore.pigment(name)
    assert explore.pigment("white")
    assert explore.pigment("Green") == explore.pigment("green") != explore.pigment("Yellow")
    assert Path("docs/swatches.png").is_file()
