"""Public page names and paths shared by the generated ledger views."""
from html import escape
from typing import NamedTuple


class Destination(NamedTuple):
    label: str
    href: str

    @property
    def file(self):
        return self.href.partition("#")[0]

    def link(self, prefix=""):
        return f'<a href="{escape(prefix + self.href)}">{escape(self.label)}</a>'


EXPLORE = Destination("Explore", "index.html")
SEARCH = Destination("Search Paints", "search.html")
DATABASE = Destination("Database", "database.html")
VALIDATION = Destination("Validation", "validation.html")
METHODOLOGY = Destination("Methodology", "methods.html")
TIMELINES = Destination("Timelines", "comparisons.html#timelines")
CROSS_COUNTRY = Destination("Brands Across Countries", "comparisons.html#cross-country")
CLAIMS = Destination("Label Claims vs Results", "label-vs-lab.html")
RETEST = Destination("Retest Priorities", "retest-radar.html")
SCREENING = Destination("XRF screening", "screening.html")

PRIMARY = (EXPLORE, SEARCH, DATABASE, VALIDATION, METHODOLOGY)
RESEARCH = (TIMELINES, CROSS_COUNTRY, CLAIMS, RETEST)
