# U of T St. George campus map

An updated map of the University of Toronto St. George campus with every building labelled by its two-letter building code.

- `site/` — interactive Leaflet map (open `site/index.html` through a local web server, e.g. `python -m http.server`).
- `print/uoft-st-george-campus-map.pdf` — printable 11×17 map with an A–F / 1–5 grid and a building index.
- `data/uoft-st-george-buildings.geojson` — building footprints tagged with `code`, `name`, `address`, `group`.
- `data/uoft-st-george-building-codes.csv` — the code list.
- `scripts/` — the pipeline used to build it.

## Rebuilding

1. `scripts/ov.py` downloads buildings, addresses, roads and land use for the campus bounding box from the Overture Maps release on S3 (`pip install pyarrow shapely`).
2. `scripts/rules.py` holds the official codes (from map.utoronto.ca) and how each one is matched: by OSM building name, by address, or by U of T's marker coordinates.
3. `scripts/match.py rules.json coded.geojson` joins codes to footprints and reports anything unmatched.
4. `scripts/build.py` writes the web map's data; `scripts/pdf.py` draws the printable PDF (`pip install matplotlib`).

The scripts use the working paths they were written with (`/tmp/work`, `/home/user/site`); adjust them before re-running.

## Sources

- Building footprints and streets © OpenStreetMap contributors (ODbL), via Overture Maps.
- Building codes: University of Toronto campus map (map.utoronto.ca), December 2026.

Notes: U of T's list gives `WO` to both Rotman Commerce and Woodsworth College Residence; `WO` is used for the residence here. Academic Wood Tower and Schwartz Reisman Innovation Campus are drawn but have no code yet. Fisher House, More House, Sullivan House and the Nona Macdonald Visitors Centre are shown as points.
