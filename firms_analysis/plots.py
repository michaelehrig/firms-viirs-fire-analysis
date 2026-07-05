"""
Plotting functions for FIRMS fire-detection data.

Each `plot_*` function takes the combined fire-detection DataFrame (and
sometimes a specific `FireCase`) and saves a figure to `outputs/`. All
maps are reprojected to Web Mercator so they can be drawn over a
Contextily basemap.
"""

import contextily as cx
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from shapely.geometry import box

from .config import BASEMAP_SOURCE, DPI, FIRE_CASES, NATURAL_EARTH_COUNTRIES, WEB_MERCATOR
from .config import FireCase
from .geo import make_case_centres, make_grid, make_points, split_case_names_by_start_year


def add_explanation_box(
    ax,
    text: str,
    y_position: float = -0.22,
    bottom_margin: float = 0.30,
) -> None:
    """Add a small boxed "how to read this map" caption below an axes."""
    fig = ax.figure

    # Reserve space below the axes so the explanation box is not cut off.
    fig.subplots_adjust(bottom=bottom_margin)

    ax.text(
        0.5,
        y_position,
        text,
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=8.5,
        clip_on=False,
        bbox={
            "boxstyle": "round,pad=0.45",
            "facecolor": "white",
            "edgecolor": "black",
            "alpha": 0.9,
        },
        zorder=10,
    )


def plot_fire_maps(
    all_fires: pd.DataFrame,
    case: FireCase = FIRE_CASES[0],
) -> None:
    """Plot individual hotspot detections for one fire case, coloured by day."""
    part = all_fires[all_fires["case_slug"] == case.slug]
    points = make_points(part).to_crs(WEB_MERCATOR)

    bounds = gpd.GeoSeries([box(*case.bbox)], crs="EPSG:4326").to_crs(
        WEB_MERCATOR
    )
    west, south, east, north = bounds.total_bounds

    fig, ax = plt.subplots(figsize=(8, 9), dpi=DPI)

    ax.set_xlim(west, east)
    ax.set_ylim(south, north)

    cx.add_basemap(
        ax,
        source=BASEMAP_SOURCE,
        zoom="auto",
        attribution_size=7,
    )

    bounds.boundary.plot(
        ax=ax,
        linewidth=1.2,
        edgecolor="black",
        zorder=2,
    )

    if not points.empty:
        points["day_number"] = (
            points["acq_datetime_utc"] - points["acq_datetime_utc"].min()
        ).dt.days

        marker_size = points["frp"].clip(lower=0, upper=40).add(2)

        points.plot(
            ax=ax,
            column="day_number",
            markersize=marker_size,
            alpha=0.65,
            legend=True,
            cmap="inferno",
            zorder=3,
            legend_kwds={
                "label": "Days since first FIRMS detection",
                "shrink": 0.75,
            },
        )

    add_explanation_box(
        ax,
        "How to read this map\n"
        "Colour: days since the first FIRMS detection\n"
        "in this case window\n"
        "Later colours do not mean the satellite missed\n"
        "the same fire for days\n"
        "They can show later spread, new hotspots,\n"
        "overpass timing, cloud/smoke cover,\n"
        "or fires too small/cool to detect earlier\n"
        "Point size: strength of the thermal signal",
        y_position=-0.22,
        bottom_margin=0.34,
    )

    ax.set_title(case.name)
    ax.set_xlabel("Web Mercator x")
    ax.set_ylabel("Web Mercator y")

    fig.suptitle(
        f"NASA FIRMS VIIRS hotspot detections: {case.name}"
    )

    fig.savefig(f"outputs/firms_fire_map_{case.slug}_2.png", dpi=DPI)
    plt.close(fig)


def plot_daily_metric_split_by_period(
    all_fires: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
    output_path: str,
    log_scale: bool = True,
) -> None:
    """Plot a daily time series metric, split into a before/after-2022 pair
    of subplots so cases from very different years remain readable.
    """
    daily = (
        all_fires
        .groupby(["case", "acq_day"], as_index=False)
        .agg(
            detections=("latitude", "size"),
            total_frp=("frp", "sum"),
        )
        .sort_values(["case", "acq_day"])
    )

    before_2022, after_2022 = split_case_names_by_start_year(FIRE_CASES)
    case_labels = {case.name: case.label for case in FIRE_CASES}

    fig, (ax_before, ax_after) = plt.subplots(
        1,
        2,
        figsize=(14, 6),
        sharey=True,
        dpi=DPI,
    )

    def plot_group(
        ax,
        case_names: list[str],
        subtitle: str,
    ) -> None:
        for case_name in case_names:
            part = daily[daily["case"] == case_name]

            if part.empty:
                continue

            ax.plot(
                pd.to_datetime(part["acq_day"]),
                part[metric],
                marker="x",
                linewidth=1.2,
                markersize=4,
                label=case_labels.get(case_name, case_name),
            )

        ax.set_title(subtitle)
        ax.set_xlabel("Date")
        ax.grid(alpha=0.25)
        ax.tick_params(axis="x", labelrotation=35)
        ax.legend(fontsize=7, loc="best")

        if log_scale:
            ax.set_yscale("log")

    plot_group(
        ax_before,
        before_2022,
        "Cases before 2022",
    )

    plot_group(
        ax_after,
        after_2022,
        "Cases from 2022 onward",
    )

    # Put the shared y-axis in the middle.
    ax_before.yaxis.tick_right()
    ax_before.yaxis.set_label_position("right")
    ax_before.set_ylabel(ylabel, labelpad=12)

    ax_before.tick_params(
        axis="y",
        left=False,
        labelleft=False,
        right=True,
        labelright=True,
    )

    ax_after.tick_params(
        axis="y",
        left=False,
        labelleft=False,
        right=False,
        labelright=False,
    )

    # Hide the outer y-axis spine and keep the central one.
    ax_before.spines["left"].set_visible(False)
    ax_after.spines["left"].set_visible(False)
    ax_after.spines["right"].set_visible(False)

    fig.suptitle(title)
    fig.subplots_adjust(wspace=0.08, bottom=0.18, top=0.88)

    fig.savefig(output_path, dpi=DPI)
    plt.close(fig)


def plot_daily_detections(all_fires: pd.DataFrame) -> None:
    """Daily detection counts, split by pre/post-2022 cases."""
    plot_daily_metric_split_by_period(
        all_fires=all_fires,
        metric="detections",
        ylabel="Nominal/high-confidence VIIRS detections",
        title="Daily FIRMS detections",
        output_path="outputs/firms_daily_detections.png",
        log_scale=True,
    )


def plot_daily_frp(all_fires: pd.DataFrame) -> None:
    """Daily total Fire Radiative Power, split by pre/post-2022 cases."""
    plot_daily_metric_split_by_period(
        all_fires=all_fires,
        metric="total_frp",
        ylabel="Total Fire Radiative Power",
        title="Daily Fire Radiative Power",
        output_path="outputs/firms_daily_frps.png",
        log_scale=True,
    )


def plot_grid_density(
    all_fires: pd.DataFrame,
    case: FireCase = FIRE_CASES[0],
) -> None:
    """Plot a gridded heatmap of detection counts for one fire case."""
    part = all_fires[all_fires["case_slug"] == case.slug]

    points = make_points(part)
    grid = make_grid(case.bbox, cell_size=0.05)

    joined = gpd.sjoin(points, grid, predicate="within", how="left")
    counts = joined.groupby("index_right").size().rename("detections")

    grid = grid.join(counts).fillna({"detections": 0})
    grid = grid[grid["detections"] > 0]

    points = points.to_crs(WEB_MERCATOR)
    grid = grid.to_crs(WEB_MERCATOR)

    bounds = gpd.GeoSeries([box(*case.bbox)], crs="EPSG:4326").to_crs(
        WEB_MERCATOR
    )
    west, south, east, north = bounds.total_bounds

    fig, ax = plt.subplots(figsize=(8, 9), dpi=DPI)

    ax.set_xlim(west, east)
    ax.set_ylim(south, north)

    cx.add_basemap(
        ax,
        source=BASEMAP_SOURCE,
        zoom="auto",
        attribution_size=7,
    )

    grid.plot(
        ax=ax,
        column="detections",
        legend=True,
        cmap="magma",
        edgecolor="none",
        alpha=0.85,
        zorder=2,
        legend_kwds={
            "label": "Detections per grid cell",
            "shrink": 0.75,
        },
    )

    points.plot(
        ax=ax,
        markersize=0.2,
        alpha=0.25,
        color="black",
        zorder=1,
    )

    bounds.boundary.plot(
        ax=ax,
        linewidth=1.2,
        edgecolor="black",
        zorder=4,
    )

    add_explanation_box(
        ax,
        "How to read this map\n"
        "Each coloured square is one grid cell\n"
        "Grid size: 0.05° × 0.05° latitude/longitude\n"
        "Colour: number of detections in the cell\n"
        "Black dots: individual detections",
        y_position=-0.22,
        bottom_margin=0.32,
    )

    ax.set_title(f"Hotspot density grid: {case.name}")
    ax.set_xlabel("Web Mercator x")
    ax.set_ylabel("Web Mercator y")

    fig.savefig(f"outputs/firms_grid_density_{case.slug}_2.png", dpi=DPI)
    plt.close(fig)


def plot_fire_case_locations(cases: list[FireCase] = FIRE_CASES) -> None:
    """Plot an overview map of Australia showing each fire case's location."""
    world = gpd.read_file(NATURAL_EARTH_COUNTRIES)
    australia = world[world["NAME"] == "Australia"].copy()

    centres = make_case_centres(cases)

    fig, ax = plt.subplots(figsize=(8, 9), dpi=DPI)

    australia.plot(
        ax=ax,
        color="whitesmoke",
        edgecolor="darkgrey",
        linewidth=1.0,
        zorder=1,
    )

    centres.plot(
        ax=ax,
        color="crimson",
        markersize=40,
        zorder=3,
    )

    for _, row in centres.iterrows():
        ax.annotate(
            row["label"],
            xy=(row.geometry.x, row.geometry.y),
            xytext=(-14, 6),
            textcoords="offset points",
            fontsize=6.5,
            color="black",
            bbox={
                "boxstyle": "round,pad=0.15",
                "facecolor": "mistyrose",
                "edgecolor": "none",
                "alpha": 0.60,
            },
            zorder=2,
        )

    add_explanation_box(
        ax,
        "How to read this map\n"
        "Red markers = centre points of the bounding boxes\n"
        "used for each fire case\n"
        "These are overview locations only",
        y_position=-0.20,
        bottom_margin=0.28,
    )

    minx, miny, maxx, maxy = australia.total_bounds
    ax.set_xlim(minx - 2, maxx + 2)
    ax.set_ylim(miny - 2, maxy + 2)

    ax.set_title("Overview of selected Australian fire case locations")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")

    fig.savefig("outputs/firms_fire_case_locations_australia.png", dpi=DPI)
    plt.close(fig)
