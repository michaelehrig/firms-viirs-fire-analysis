"""
Downloading and cleaning NASA FIRMS hotspot data.

The FIRMS "area" API returns a plain CSV for a bounding box, a source
(satellite/sensor), a start date, and a day range (max ~10 days per
request). This module chunks longer date windows into requests small
enough for the API, caches the combined result per fire case on disk,
and applies some light cleaning (timestamps, confidence labels,
confidence filtering).
"""

from datetime import date, timedelta
from io import StringIO
from time import sleep

import pandas as pd
import requests

from .config import DATA_DIR, MAX_DAY_RANGE, SOURCE, BASE_URL
from .config import FireCase


def firms_area_url(
    map_key: str,
    source: str,
    bbox: tuple[float, float, float, float],
    start: str,
    day_range: int,
) -> str:
    """Build a FIRMS "area" API URL for a bounding box and date window."""
    area = ",".join(f"{value:.4f}" for value in bbox)
    return f"{BASE_URL}/area/csv/{map_key}/{source}/{area}/{day_range}/{start}"


def date_chunks(start: str, end: str, max_days: int = MAX_DAY_RANGE):
    """Split a [start, end] date range into (chunk_start, day_range) pairs.

    FIRMS' area API only accepts a limited number of days per request, so
    long fire windows need to be requested in several smaller chunks.
    """
    current = date.fromisoformat(start)
    stop = date.fromisoformat(end)

    while current <= stop:
        chunk_end = min(current + timedelta(days=max_days - 1), stop)
        day_range = (chunk_end - current).days + 1
        yield current.isoformat(), day_range
        current = chunk_end + timedelta(days=1)


def read_firms_csv(url: str) -> pd.DataFrame:
    """Fetch and parse a single FIRMS CSV response.

    Returns an empty DataFrame if FIRMS reports no fires for that
    window, and raises if the response doesn't look like a FIRMS CSV
    at all (e.g. an error/quota message).
    """
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    text = response.text.strip()
    if not text or text.lower().startswith("no fires"):
        return pd.DataFrame()

    df = pd.read_csv(StringIO(text))

    if "latitude" not in df.columns or "longitude" not in df.columns:
        raise RuntimeError(f"Unexpected FIRMS response:\n{text[:500]}")

    return df


def clean_firms_data(df: pd.DataFrame, case: FireCase) -> pd.DataFrame:
    """Tag rows with case metadata, parse timestamps, and filter confidence."""
    df = df.copy()
    df["case"] = case.name
    df["case_slug"] = case.slug

    acq_time = df["acq_time"].astype(str).str.zfill(4)
    df["acq_datetime_utc"] = pd.to_datetime(
        df["acq_date"].astype(str) + " " + acq_time,
        format="%Y-%m-%d %H%M",
        utc=True,
    )
    df["acq_day"] = df["acq_datetime_utc"].dt.date

    confidence_map = {"l": "low", "n": "nominal", "h": "high"}
    df["confidence_label"] = (
        df["confidence"]
        .map(confidence_map)
        .fillna(df["confidence"].astype(str))
    )

    # Drop low-confidence detections, which are more likely to be
    # false positives (e.g. sun glint, reflective surfaces).
    df = df[df["confidence"].isin(["n", "h"])].reset_index(drop=True)

    return df


def fetch_fire_case(
    case: FireCase,
    map_key: str,
    source: str = SOURCE,
    refresh: bool = False,
) -> pd.DataFrame:
    """Download (or load from cache) all FIRMS detections for a fire case.

    Results are cached to `data/firms/{slug}_{source}.csv` so repeated
    runs don't re-hit the API. Pass `refresh=True` to force a re-download.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = DATA_DIR / f"{case.slug}_{source}.csv"

    if cache_path.exists() and not refresh:
        return pd.read_csv(cache_path, parse_dates=["acq_datetime_utc"])

    frames = []

    for start, day_range in date_chunks(case.start, case.end):
        url = firms_area_url(map_key, source, case.bbox, start, day_range)
        print(f"Downloading {case.name}: {start} +{day_range - 1} days")
        frame = read_firms_csv(url)

        if not frame.empty:
            frames.append(frame)

        # Be polite to the API between chunked requests.
        sleep(0.2)

    if not frames:
        return pd.DataFrame()

    df = pd.concat(frames, ignore_index=True).drop_duplicates()
    df = clean_firms_data(df, case)
    df.to_csv(cache_path, index=False)

    return df
