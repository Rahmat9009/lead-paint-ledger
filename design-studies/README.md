# Design studies

Eight visual directions for Lead Paint Ledger, built as static HTML/CSS with the real text and numbers from `docs/`:

| Folder | Direction |
|---|---|
| `dossier/` | Evidence dossier: an investigative case file with serif headlines, paper tones, a highlighted PDF page and stamped dates |
| `lab-report/` | Lab report: a monochrome instrument readout with dense tables, monospace numbers and lead-chromate yellow for results above the limit |
| `paint-chip/` | Paint chip: swatch cards coloured by each sample's paint colour, with big numbers |
| `atlas/` | Nautical atlas: a sea chart where the map leads, a cartouche hero and an inset map of the Philippines |
| `bulletin/` | Public bulletin: safety-signage poster with condensed capitals, safety orange and warning plates |
| `riso/` | Riso zine: two-ink blue and fluoro pink print with halftone dots and overprinted shadows |
| `exhibition/` | Exhibition: museum wall labels, white space and the sample shown as an object in a vitrine |
| `account-ledger/` | Account ledger: green-ruled bookkeeping paper, dated entries and red ink for results above the limit |

Each folder has `index.html` (hero, three entry cards, country explorer with map) and `philippines.html` (the Philippines law vs reality card and the Sinag Paint Aerosol brand page). `index.html` in this folder is a gallery with every direction in a 1280 px desktop frame and a 375 px phone frame.

## Open the gallery

From the repository root:

```
python -m http.server 8000
```

Then open http://localhost:8000/design-studies/. Serving from the repository root keeps the links into `docs/` working. Opening `design-studies/index.html` directly from disk also works in most browsers.

## Map

Every direction's country explorer includes the map from the live site (`pipeline/explore_atlas.html`, Natural Earth outlines). `map_svg.py` reads that markup and redraws it for each direction:

- Countries are shaded by the share above the limit in their latest post-law study: under 25%, 25–59%, 60% or more, or a dashed outline when there is no post-law study.
- Each country is a link to its timeline in `docs/`, and its accessible name gives the limit, the effective date and the latest result.
- Typing in the filter dims the countries that do not match.
- Inset maps (`only=` and `view=`) are images, not links.

## AI illustration slots

Hatched boxes labelled "AI illustration — no real brands" mark where a generated image or short loop would go. Each contains the exact generation prompt. The prompts ask for no logos, no readable text and no people.

## Editing

The pages are generated so that all eight directions share one copy of the content:

- `content.py`: text and figures copied verbatim from `docs/` (commit 14c79de). Change the data and rebuild `docs/` rather than editing numbers here.
- `build_studies.py`: shared helpers, the first three layouts, the map styles and the gallery.
- `more_directions.py`: the five newer layouts.
- `map_svg.py`: the map component.

Run `python design-studies/build_studies.py` to regenerate every page and the gallery.

Nothing here changes `docs/` or `pipeline/build_site.py`.
