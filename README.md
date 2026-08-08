# US Mills & Timber Operations Map

Interactive map of US primary wood-processing facilities (8,296 and counting), stitched
from public sources, overlaid with recent timber-harvest activity. First milestone of a
larger project: mesh mills with timber supply and lumber flows to find wood-basket
supply-demand discrepancies. Data-source research lives in [DATA-LANDSCAPE.md](DATA-LANDSCAPE.md).

## Quickstart

```bash
# 1. fetch all sources (each takes seconds to minutes; FACTS ~7 min)
python pipeline/fetch_frs.py
python pipeline/fetch_sref.py
python pipeline/fetch_states_se.py
python pipeline/fetch_states_nw.py
python pipeline/fetch_ops_west.py
python pipeline/fetch_ops_federal.py

# 2. merge + dedupe mills -> data/mills.geojson
python pipeline/merge.py

# 2b. (optional) analysis grid: satellite loss + mill distances
#     needs the project venv: python -m venv .venv && .venv\Scripts\pip install numpy tifffile imagecodecs
.venv/Scripts/python pipeline/build_grid.py --vectors
.venv/Scripts/python pipeline/build_grid.py --granule 40N_090W   # x15 granules; --list shows status
.venv/Scripts/python pipeline/build_grid.py --finalize           # -> data/analysis/activity_grid.geojson

# 3. serve and open the map (keep this running while using the map)
python -m http.server 8123
# -> http://localhost:8123/web/
```

Two pages share one map engine:

- **`/web/` — the interactive app**: sidebar controls, streets + satellite (Esri
  imagery) basemaps, mill-type toggles, harvest polygons colored by year,
  per-layer date ranges, analysis-grid metrics, click popups everywhere, and
  collapsible explainer notes on each sidebar section.
- **`/web/story.html` — the scrollable data story**: full-bleed pinned map with
  explainer sections scrolling over it; each section drives the map (camera,
  layers, metric) to show what it describes — the permit-net origin of the mill
  data, the West Coast's Forest Practices Acts, the South's satellite-only
  visibility, and how to read the analysis grid. Linked from the app sidebar. If a layer shows "load failed", the server isn't
running — restart it and re-tick the box. When editing `web/app.js`, bump the
`?v=N` in `index.html`'s script tag to bust browser caching.

Python 3.13 stdlib only — no dependencies to install.

## Mill sources (data/raw/*.json)

| Source | Fetcher | Coverage | Records |
|---|---|---|---|
| EPA ECHO/FRS, NAICS 3211xx + 3221xx | `fetch_frs.py` | national backbone | 5,216 |
| SREF Primary Forest Products Locator | `fetch_sref.py` | 12 southern states | 1,872 |
| State GIS: GA, AL, TX, SC, MS, LA | `fetch_states_se.py` | Southeast | 1,518 |
| State GIS: MI, WI, CO, MT, WY, SD, NM, UT, ID | `fetch_states_nw.py` | North + West | 1,021 |

Merged by `pipeline/merge.py`: cross-source dedupe via proximity (≤1.5 km) + fuzzy name
match; state directories > SREF > FRS for canonical attributes. Stats in `data/merge_stats.json`.

## Operations layers (data/ops/*.geojson)

| Layer | Coverage | Features |
|---|---|---|
| Oregon FERNS notifications | 2025–26 filings (all operation types, not just harvest) | 34,466 |
| Washington DNR FPA active harvest | current applications | 13,566 |
| CAL FIRE THPs | plan years 2024+ | 8,256 |
| USFS FACTS timber harvests | completed 2020+, national forests | 46,232 |
| Satellite-detected forest loss | 2020–2025, national, 30 m (UMD/Hansen via GFW tiles) | raster |

Layer configs (service URLs, filters, popup fields): `web/ops_layers_*.json`.

## Analysis grid (data/analysis/activity_grid.geojson)

~0.2° cells (~150 sq mi) over CONUS, built by `pipeline/build_grid.py` from Hansen
GFC source granules (lossyear + treecover2000, release auto-detected) plus the ops
vectors and mill points. Per cell: forest acres c. 2020, satellite loss acres
2020+ (annualized as % of forest = harvest intensity), permitted + FACTS acres,
and distance to nearest sawlog mill (sawmill/panel) and nearest pulpwood consumer
(pulp/chip/pellet). Map: "Analysis grid" section, one metric at a time.
Reading guide: high intensity + far from mills = wood traveling far or missing
mills; check mill-coverage confidence (CBP ratios) before calling it a discrepancy.
Fire/storm loss is NOT masked yet — western cells especially may reflect burns.

## Known caveats (v0)

- **FRS records** are facilities with environmental permits; the wood NAICS may be a
  secondary activity, small unpermitted mills are missing, and closed facilities linger
  (ECHO active flag kept in `status` where present).
- **Coverage holes**: WA/OR/NC/VA/FL and the Northeast have no public state mill GIS —
  those states rely on FRS alone. No capacity data anywhere (commercial-only).
- **OR FERNS** includes non-harvest operations (spraying, road work) — filter `ActType`
  for harvest-only. **WA FPA** includes some expired/withdrawn permits — filter `DECISION`.
- Permit/notification polygons are statements of intent, not confirmation harvest occurred.
- **Satellite loss** is stand-replacement from ANY cause (harvest, fire, storm, conversion).
  In the South it is predominantly harvest; in the West, cross-check against fire perimeters.
  Imagery-derived, so it lags ~6-18 months and won't match permit dates exactly.
- 12 mill records lack coordinates (`data/mills_nocoords.json`, awaiting geocoding).

## Next milestones

1. Timber-supply layer: FIA EVALIDator circle retrievals per mill (growth/removals per wood basket).
2. TPO county demand aggregates + growth-to-drain choropleth by product class.
3. Mill status currency: WARN notices + curtailment tracking.
4. Satellite harvest detection for the South (no permit data exists there).
