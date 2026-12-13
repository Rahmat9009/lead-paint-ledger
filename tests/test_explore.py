"""Consumer views must retain the full lab population and dated evidence."""
from html.parser import HTMLParser
from pathlib import Path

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
    intro = explore.problem(rows)
    assert intro in Path("docs/index.html").read_text(encoding="utf8")
    assert "five spray paint samples" in intro and "90&nbsp;ppm limit" in intro
    assert "78,000&nbsp;ppm" in intro and "philippines-2023%3APH-36" in intro
    example = next(row for row in rows if row["sample_id"] == "philippines-2023:PH-36")
    assert explore.problem(rows + [dict(example, lab_duplicate="true")]) == intro
    assert "study-example" not in explore.problem([dict(example, above_limit="unknown")])


def test_every_page_uses_shared_identity():
    mark = Path("pipeline/mark.svg").read_text(encoding="utf8").strip()
    for page in Path("docs").rglob("*.html"):
        source = page.read_text(encoding="utf8")
        prefix = "../" if page.parent.name == "brands" else ""
        assert mark in source, page
        header = source.split("<header", 1)[1].split("</header>", 1)[0]
        footer = source.split("<footer", 1)[1].split("</footer>", 1)[0]
        for label, items in (("Primary", navigation.PRIMARY), ("Research", navigation.RESEARCH)):
            group = header.split(f'<nav aria-label="{label}"', 1)[1].split("</nav>", 1)[0]
            assert group.split(">", 1)[1] == "".join(item.link(prefix) for item in items), page
        for item in (navigation.SEARCH, *navigation.RESEARCH, navigation.SCREENING):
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
