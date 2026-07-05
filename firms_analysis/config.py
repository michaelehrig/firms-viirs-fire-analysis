"""
Configuration for the FIRMS fire-analysis project.

This module centralises all constants, credentials, and the static
dataset of Australian fire cases (`FIRE_CASES`) that the rest of the
package builds on. Nothing in here performs network I/O or plotting;
it is pure configuration.
"""

import os
from dataclasses import dataclass
from pathlib import Path

import contextily as cx

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
DATA_DIR = Path("data/firms")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# FIRMS API
# ---------------------------------------------------------------------------
# The FIRMS "area" API only allows a maximum of 10 days per request; we use
# 5 to stay comfortably under rate limits and keep individual downloads small.
MAX_DAY_RANGE = 5

BASE_URL = "https://firms.modaps.eosdis.nasa.gov/api"

# VIIRS S-NPP, ~375m resolution. See NASA FIRMS docs for other sources
# (e.g. "VIIRS_NOAA20_NRT", "MODIS_NRT").
SOURCE = "VIIRS_SNPP_SP"

# Your personal FIRMS MAP_KEY, generated at:
# https://firms.modaps.eosdis.nasa.gov/api/map_key/
# Set it as an environment variable rather than hard-coding it:
#   export FIRMS_MAP_KEY="your_key_here"
MAP_KEY = os.environ["FIRMS_MAP_KEY"]

# ---------------------------------------------------------------------------
# Reference / basemap data
# ---------------------------------------------------------------------------
NATURAL_EARTH_COUNTRIES = (
    "https://naturalearth.s3.amazonaws.com/"
    "110m_cultural/ne_110m_admin_0_countries.zip"
)

WEB_MERCATOR = "EPSG:3857"
BASEMAP_SOURCE = cx.providers.OpenStreetMap.Mapnik
# alternatives:
# cx.providers.OpenStreetMap.Mapnik        - has labels
# cx.providers.CartoDB.DarkMatterNoLabels  - much darker, no labels
# cx.providers.CartoDB.PositronNoLabels    - lighter, no labels
# cx.providers.CartoDB.VoyagerNoLabels     - no labels, darker colours

DPI = 450


# ---------------------------------------------------------------------------
# Fire case dataset
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class FireCase:
    """A single bushfire event to download and analyse."""

    slug: str
    name: str
    label: str
    bbox: tuple[float, float, float, float]  # west, south, east, north
    start: str                              # YYYY-MM-DD
    end: str                                # YYYY-MM-DD, inclusive


FIRE_CASES = [
    FireCase(
        slug="east_gippsland",
        name="East Gippsland / Mallacoota 2019-20",
        label="East Gippsland",
        bbox=(146.0, -38.4, 150.4, -36.0),
        start="2019-12-20",
        end="2020-01-20",
    ),
    FireCase(
        slug="kangaroo_island",
        name="Kangaroo Island 2019-20",
        label="Kangaroo Island",
        bbox=(136.45, -36.20, 138.20, -35.55),
        start="2019-12-20",
        end="2020-01-22",
    ),
    FireCase(
        slug="wooroloo_perth_hills",
        name="Wooroloo / Perth Hills 2021",
        label="Wooroloo",
        bbox=(115.75, -32.15, 116.45, -31.55),
        start="2021-02-01",
        end="2021-02-08",
    ),
    FireCase(
        slug="barkly_fire_complex",
        name="Barkly Fire Complex 2023",
        label="Barkly",
        bbox=(132.5, -21.8, 137.8, -17.6),
        start="2023-08-29",
        end="2023-10-23",
    ),
    FireCase(
        slug="western_downs_tara",
        name="Western Downs / Tara 2023",
        label="Western Downs",
        bbox=(149.0, -28.4, 151.4, -26.1),
        start="2023-10-15",
        end="2023-11-07",
    ),
    FireCase(
        slug="hudson_lightning_ridge",
        name="Hudson / Lightning Ridge 2023",
        label="Hudson",
        bbox=(147.1, -30.4, 149.2, -28.6),
        start="2023-11-10",
        end="2023-11-25",
    ),
    FireCase(
        slug="grampians_gariwerd",
        name="Grampians / Gariwerd 2024-25",
        label="Grampians",
        bbox=(141.9, -38.1, 143.8, -36.5),
        start="2024-12-17",
        end="2025-02-10",
    ),
    FireCase(
        slug="west_coast_tasmania_complex",
        name="West Coast Tasmania Complex 2025",
        label="Tasmania",
        bbox=(144.0, -42.5, 146.8, -40.6),
        start="2025-02-03",
        end="2025-03-31",
    ),
]
