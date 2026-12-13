# Design studies

Three visual directions for Lead Paint Ledger, built as static HTML/CSS with the real text and numbers from `docs/`:

| Folder | Direction |
|---|---|
| `dossier/` | Evidence dossier: an investigative case file with serif headlines, paper tones, a highlighted PDF page and stamped dates |
| `lab-report/` | Lab report: a monochrome instrument readout with dense tables, monospace numbers and lead-chromate yellow for results above the limit |
| `paint-chip/` | Paint chip: swatch cards coloured by each sample's paint colour, with big numbers |

Each folder has `index.html` (hero, three entry cards, country explorer) and `philippines.html` (the Philippines law vs reality card and the Sinag Paint Aerosol brand page). `index.html` in this folder is a gallery with every direction in a 1280 px desktop frame and a 375 px phone frame.

## Open the gallery

From the repository root:

```
python -m http.server 8000
```

Then open http://localhost:8000/design-studies/. Serving from the repository root keeps the links into `docs/` working. Opening `design-studies/index.html` directly from disk also works in most browsers.

## AI illustration slots

Hatched boxes labelled "AI illustration — no real brands" mark where a generated image or short loop would go. Each contains the exact generation prompt. The prompts ask for no logos, no readable text and no people.

## Editing

The pages are generated so that all three directions share one copy of the content:

- `content.py`: text and figures copied verbatim from `docs/` (commit 14c79de). Change the data and rebuild `docs/` rather than editing numbers here.
- `build_studies.py`: the three layouts and their CSS. Run `python design-studies/build_studies.py` to regenerate.

Nothing here changes `docs/` or `pipeline/build_site.py`.
