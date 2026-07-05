"""
Pipeline entry point: download every fire case, then generate all plots.

Run via `python run.py` from the repository root, or
`python -m firms_analysis.main`.
"""

import pandas as pd

from .config import FIRE_CASES, MAP_KEY
from .fetch import fetch_fire_case
from .plots import (
    plot_daily_detections,
    plot_daily_frp,
    plot_fire_case_locations,
    plot_fire_maps,
    plot_grid_density,
)


def main() -> None:
    frames = [
        fetch_fire_case(case, map_key=MAP_KEY)
        for case in FIRE_CASES
    ]

    all_fires = pd.concat(
        [frame for frame in frames if not frame.empty],
        ignore_index=True,
    )

    print(all_fires.groupby("case").size().sort_values(ascending=False))

    plot_fire_case_locations(FIRE_CASES)

    plot_daily_detections(all_fires)
    plot_daily_frp(all_fires)

    for case in FIRE_CASES:
        plot_fire_maps(all_fires, case)
        plot_grid_density(all_fires, case)


if __name__ == "__main__":
    main()
