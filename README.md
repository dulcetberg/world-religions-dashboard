# World Religions, Mapped for Real

A full rebuild of one of my earliest AI-assisted projects, originally built as a
gift for a friend who practices Ásatrú, a modern Norse Heathen faith. The
original version turned out to be running on fake data: the notebook's own
comments read "Mock Data," every religion had a single hardcoded lat/lon
centroid, and country borders were four-point rectangles typed by hand. This
replaces all of it with real, sourced data.

**Live map:** https://bergstromgis.com/religions/

## What's real

- **Country religious composition** — Pew Research Center's Global Religious
  Landscape estimates for 2010 and 2020 (via
  [Our World in Data](https://ourworldindata.org/grapher/share-of-population-by-religious-affiliation)),
  for 168 countries.
- **Country geometry** — real [Natural Earth](https://www.naturalearthdata.com/)
  110m admin-0 boundaries, not hand-drawn shapes.
- **Pagan & Heathen sites** — 324 real OpenStreetMap points worldwide tagged
  `religion=pagan`, including 10 explicitly tagged `denomination=asatru` or
  `norse`. Genuinely sparse, crowd-mapped coverage, not a census, and the map
  says so.
- **Iceland's Ásatrú membership** — a real annual time series from
  [Statistics Iceland](https://px.hagstofa.is/pxen/pxweb/en/Samfelag/Samfelag__menning__5_trufelog__trufelog/MAN10001.px/),
  1998–2026: Ásatrúarfélagið (recognized as a religious organization in 1973,
  the first modern Heathen organization in the world to receive that status)
  grew from 280 members in 1998 to 6,158 in 2026.

## Pipeline

- `scripts/01_build_country_data.py` — loads the real Pew/OWID CSV into
  [DuckDB](https://duckdb.org/), computes each country's dominant religion in
  SQL, and joins it to real Natural Earth country geometry.
- `scripts/02_build_pagan_points.py` — cleans the raw OpenStreetMap Overpass
  export into a proper GeoJSON point layer.
- `data/` holds the intermediate and final outputs, including `bundle.json`,
  the single file the frontend actually fetches.
- `index.html` is the static frontend: Leaflet, vanilla JS, no framework.

## Where the real data runs out

Sikhism, Jainism, Baha'i, and other smaller world religions aren't broken out
as their own category on the map. That's not a shortcut I took — Pew's own
published country-level methodology doesn't break them out either; they fall
under "Other" in the source data itself.

Part of [bergstromgis.com](https://bergstromgis.com) — Brian Bergstrom's GIS portfolio.
