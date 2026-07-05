"""
Geometry helpers built on GeoPandas/Shapely.

These functions convert plain FIRMS DataFrames into GeoDataFrames,
build analysis grids, and derive simple case-level geometry (e.g. the
centre point of a bounding box) used by the plotting module.
"""

from datetime import date

import geopandas as gpd
from shapely.geometry import box, Point

from .config import FireCase


def make_points(df) -> gpd.GeoDataFrame:
    """Convert a FIRMS DataFrame (with latitude/longitude) into points."""
    return gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
        crs="EPSG:4326",
    )


def case_centre(case: FireCase) -> tuple[float, float]:
    """Return the (lon, lat) centre of a fire case's bounding box."""
    west, south, east, north = case.bbox
    centre_lon = (west + east) / 2
    centre_lat = (south + north) / 2
    return centre_lon, centre_lat


def make_case_centres(cases: list[FireCase]) -> gpd.GeoDataFrame:
    """Build a GeoDataFrame of bounding-box centre points, one per case."""
    rows = []

    for case in cases:
        centre_lon, centre_lat = case_centre(case)
        rows.append(
            {
                "case_slug": case.slug,
                "case": case.name,
                "label": case.label,
                "longitude": centre_lon,
                "latitude": centre_lat,
                "geometry": Point(centre_lon, centre_lat),
            }
        )

    return gpd.GeoDataFrame(rows, crs="EPSG:4326")


def split_case_names_by_start_year(
    cases: list[FireCase],
    split_year: int = 2022,
) -> tuple[list[str], list[str]]:
    """Split case names into two lists based on their start year.

    Used to lay fire cases out across two side-by-side subplots
    (e.g. "before 2022" vs "2022 onward").
    """
    before = []
    after = []

    for case in cases:
        start_year = date.fromisoformat(case.start).year

        if start_year < split_year:
            before.append(case.name)
        else:
            after.append(case.name)

    return before, after


def make_grid(
    bbox: tuple[float, float, float, float],
    cell_size: float = 0.05,
) -> gpd.GeoDataFrame:
    """Build a regular grid of square cells covering a bounding box.

    `cell_size` is in degrees of latitude/longitude.
    """
    west, south, east, north = bbox
    cells = []

    y = south
    while y < north:
        x = west
        while x < east:
            cells.append(
                box(
                    x,
                    y,
                    min(x + cell_size, east),
                    min(y + cell_size, north),
                )
            )
            x += cell_size
        y += cell_size

    return gpd.GeoDataFrame({"geometry": cells}, crs="EPSG:4326")
