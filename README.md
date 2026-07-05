# 🔥 FIRMS VIIRS Fire Analysis

> A data analysis portfolio project for downloading, cleaning, and visualising NASA FIRMS satellite fire-detection data for major Australian bushfires.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data%20wrangling-150458?logo=pandas&logoColor=white)
![GeoPandas](https://img.shields.io/badge/GeoPandas-spatial%20analysis-139C5A?logo=python&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-visualisation-11557C?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Status](https://img.shields.io/badge/status-learning%20project-orange)

---

<p align="center">
  <img src="docs/images/firms_fire_case_locations_australia.png" alt="Overview map of all fire case locations across Australia" width="620">
  <br>
  <em>Overview of all eight fire cases analysed in this repo</em>
</p>

## 📖 Overview

This repository pulls near-real-time fire hotspot data from **[NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/)** (Fire Information for Resource Management System) for eight notable Australian bushfire events, cleans and caches it locally, and produces a set of maps and charts to explore how each fire evolved over time and space.

It was built as a **learning / portfolio project** to practice an end-to-end geospatial data visualisation and starting analysis workflow:

- 🌐 Calling a real-world REST API with pagination/chunking constraints
- 🧹 Cleaning and structuring semi-messy satellite data
- 🗺️ Working with coordinate reference systems, bounding boxes, and spatial joins
- 📊 Producing publication-quality static maps and time-series charts

## 🔥 Fire cases included

| Case | Region | Period |
|---|---|---|
| East Gippsland / Mallacoota | Victoria | Dec 2019 – Jan 2020 |
| Kangaroo Island | South Australia | Dec 2019 – Jan 2020 |
| Wooroloo / Perth Hills | Western Australia | Feb 2021 |
| Barkly Fire Complex | Northern Territory | Aug – Oct 2023 |
| Western Downs / Tara | Queensland | Oct – Nov 2023 |
| Hudson / Lightning Ridge | New South Wales | Nov 2023 |
| Grampians / Gariwerd | Victoria | Dec 2024 – Feb 2025 |
| West Coast Tasmania Complex | Tasmania | Feb – Mar 2025 |

The full list (including bounding boxes) lives in [`firms_analysis/config.py`](firms_analysis/config.py) as a list of `FireCase` dataclass instances, so adding a new fire is a matter of appending one entry.

## 🗂️ Project structure

```
firms-viirs-fire-analysis/
├── run.py                     # entry point: python run.py
├── requirements.txt
├── .env.example                # template for your FIRMS_MAP_KEY
├── firms_analysis/
│   ├── __init__.py
│   ├── config.py               # constants, credentials, FIRE_CASES dataset
│   ├── fetch.py                # FIRMS API calls, caching, data cleaning
│   ├── geo.py                  # GeoPandas/Shapely helpers (points, grids, centroids)
│   ├── plots.py                # matplotlib + contextily map/chart generation
│   └── main.py                 # orchestrates fetch → clean → plot
├── data/
│   └── firms/                  # cached FIRMS CSVs (git-ignored, auto-created)
└── outputs/                    # generated PNG maps and charts (git-ignored)
```

The original script was split by responsibility so each piece can be read, tested, or reused independently:

- **`config.py`** — no side effects beyond directory creation; safe to import anywhere.
- **`fetch.py`** — all network I/O and on-disk caching for FIRMS data.
- **`geo.py`** — pure geometry transforms, no plotting or I/O.
- **`plots.py`** — all figure generation; each function saves one PNG to `outputs/`.
- **`main.py`** — thin orchestration layer tying the above together.

## ⚙️ Setup

### 1. Clone and install dependencies

```bash
git clone https://github.com/michaelehrig/firms-viirs-fire-analysis.git
cd firms-viirs-fire-analysis
python -m venv .venv && source .venv/bin/activate  # optional but recommended
pip install -r requirements.txt
```

### 2. Get a FIRMS MAP_KEY

FIRMS data access requires a free API key:

1. Request one at [firms.modaps.eosdis.nasa.gov/api/map_key](https://firms.modaps.eosdis.nasa.gov/api/map_key/)
2. Export it as an environment variable:

   ```bash
   export FIRMS_MAP_KEY="your_map_key_here"
   ```

   Or copy [`.env.example`](.env.example) to `.env` and load it with your preferred method (e.g. `python-dotenv`, `direnv`, or `source .env`).

### 3. Run the pipeline

```bash
python run.py
```

This will, for each fire case:

1. Download FIRMS VIIRS detections in ≤5-day chunks (cached to `data/firms/`)
2. Clean and filter the data to nominal/high-confidence detections
3. Generate a per-case hotspot map and a gridded density map in `outputs/`

...plus two cross-case comparison charts (daily detections and daily Fire Radiative Power) and one overview map of all case locations across Australia.

## 📊 What gets generated

| Output | Description |
|---|---|
| `firms_fire_case_locations_australia.png` | Overview map showing where each fire case sits on the continent |
| `firms_fire_map_<slug>.png` | Per-case map of individual detections, coloured by day since first detection |
| `firms_grid_density_<slug>.png` | Per-case gridded heatmap of detection counts (0.05° cells) |
| `firms_daily_detections.png` | Daily detection counts across all cases, split pre/post-2022 |
| `firms_daily_frps.png` | Daily total Fire Radiative Power across all cases, split pre/post-2022 |

## 📸 Example outputs

**East Gippsland / Mallacoota 2019–20** — individual detections (left) vs. gridded density (right):

<p align="center">
  <img src="docs/images/firms_fire_map_east_gippsland.png" alt="Individual FIRMS hotspot detections for East Gippsland, coloured by day since first detection" width="380">
  <img src="docs/images/firms_grid_density_east_gippsland.png" alt="Gridded detection density heatmap for East Gippsland" width="380">
</p>

**Cross-case comparisons** — daily detections and daily Fire Radiative Power, split by pre/post-2022 cases:

<p align="center">
  <img src="docs/images/firms_daily_detections.png" alt="Daily FIRMS detection counts across all fire cases" width="620">
</p>
<p align="center">
  <img src="docs/images/firms_daily_frps.png" alt="Daily total Fire Radiative Power across all fire cases" width="620">
</p>

> These are static samples committed to `docs/images/` so they render on GitHub. The full run regenerates all 19 figures into `outputs/`, which is git-ignored — copy any you want to showcase into `docs/images/` and update the paths above.

## 🧠 How it works

- **Chunked downloads** — FIRMS' area API caps requests at a handful of days, so [`fetch.date_chunks`](firms_analysis/fetch.py) breaks each fire's date range into ≤5-day windows before requesting and reassembling them.
- **Caching** — each fire case's combined, cleaned data is cached to `data/firms/{slug}_{source}.csv`, so re-running the pipeline doesn't re-hit the API unless `refresh=True` is passed.
- **Confidence filtering** — VIIRS detections are labelled `low`/`nominal`/`high` confidence; this project keeps only `nominal` and `high` to reduce false positives.
- **Web Mercator reprojection** — all mapped geometry is reprojected to `EPSG:3857` so it aligns with the [contextily](https://contextily.readthedocs.io/) OpenStreetMap basemap tiles.
- **Grid density** — [`geo.make_grid`](firms_analysis/geo.py) builds a regular grid over each case's bounding box, and a spatial join (`geopandas.sjoin`) counts detections per cell to approximate burn intensity/extent.

## 📦 Data & attribution

- **Fire detections:** [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/) — VIIRS S-NPP active fire/thermal anomaly data.
- **Country boundaries:** [Natural Earth](https://www.naturalearthdata.com/) 1:110m Cultural Vectors (public domain).
- **Basemap tiles:** [OpenStreetMap](https://www.openstreetmap.org/copyright) via [contextily](https://contextily.readthedocs.io/).

Please review the [FIRMS citation guidelines](https://www.earthdata.nasa.gov/data/tools/firms#ed-firms-citation) if you reuse this data elsewhere.

## 🎓 Learning notes

This project intentionally touches a broad slice of the data analysis / GIS toolchain:

- Working around real API limitations (rate limits, max day ranges, inconsistent "no data" responses)
- Structuring immutable config with `@dataclass(frozen=True)`
- CRS transforms and why "which projection?" matters for area/distance-based analysis
- Spatial joins (`sjoin`) for aggregating point data onto a grid
- Building comparably-scaled subplots for multi-series time-series charts

## 🚧 Possible extensions

- [ ] Add a CLI (e.g. `argparse`/`click`) to run a single fire case instead of the whole set
- [ ] Add unit tests for `date_chunks`, `clean_firms_data`, and `make_grid`
- [ ] Support additional FIRMS sources (MODIS, VIIRS NOAA-20) for cross-sensor comparison
- [ ] Add a Jupyter notebook walkthrough for interactive exploration

## 📝 License

This project is licensed under the [MIT License](LICENSE).
