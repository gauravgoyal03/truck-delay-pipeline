"""
preprocessing.py
----------------
Cleans and type-converts raw dataframes returned by data_loader.

All functions are pure (return new DataFrames) and are designed to be
called in the notebook or an orchestration script without side effects.
"""

from __future__ import annotations

import pandas as pd


# ---------------------------------------------------------------------------
# Date / time casting
# ---------------------------------------------------------------------------

def cast_datetimes(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """
    Convert string/object date columns to datetime64 across all tables.

    Operates on a copy of the input dict so originals are unchanged.
    """
    dfs = {k: v.copy() for k, v in tables.items()}

    dfs["weather_df"]["date"] = pd.to_datetime(dfs["weather_df"]["date"])
    dfs["route_weather"]["date"] = pd.to_datetime(
        dfs["route_weather"].rename(columns={"Date": "date"})["date"]
        if "Date" in dfs["route_weather"].columns
        else dfs["route_weather"]["date"]
    )
    # Re-align column name
    if "Date" in dfs["route_weather"].columns:
        dfs["route_weather"] = dfs["route_weather"].rename(columns={"Date": "date"})

    dfs["traffic_df"]["date"] = pd.to_datetime(dfs["traffic_df"]["date"])
    dfs["schedule_df"]["departure_date"] = pd.to_datetime(dfs["schedule_df"]["departure_date"])
    dfs["schedule_df"]["estimated_arrival"] = pd.to_datetime(
        dfs["schedule_df"]["estimated_arrival"]
    )

    return dfs


# ---------------------------------------------------------------------------
# Hour column → time object
# ---------------------------------------------------------------------------

def _hour_to_time(series: pd.Series) -> pd.Series:
    """Convert integer hour (e.g. 1300) to a datetime.time via a temp column."""
    formatted = series.apply(lambda x: f"{int(x):04d}")
    return pd.to_datetime(formatted, format="%H%M").dt.time


def build_custom_datetime(df: pd.DataFrame, date_col: str, hour_col: str) -> pd.DataFrame:
    """
    Add a ``custom_date`` column (datetime64) by combining *date_col* and
    *hour_col* (integer HHMM format, e.g. 1300 → 13:00).

    Returns a copy of *df* with the ``hour`` column cast to time and the new
    ``custom_date`` column inserted at position 1.
    """
    df = df.copy()
    df[hour_col] = _hour_to_time(df[hour_col])
    custom_date = pd.to_datetime(
        df[date_col].astype(str) + " " + df[hour_col].astype(str)
    )
    df.insert(1, "custom_date", custom_date)
    return df


# ---------------------------------------------------------------------------
# Deduplication helpers
# ---------------------------------------------------------------------------

def dedup_weather(weather_df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate city-weather rows and drop low-value chance columns."""
    df = weather_df.drop_duplicates(subset=["city_id", "date", "hour"])
    chance_cols = [c for c in df.columns if c.startswith("chanceof")]
    return df.drop(columns=chance_cols)


def dedup_route_weather(route_weather: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate route-weather rows and drop low-value chance columns."""
    chance_cols = [c for c in route_weather.columns if c.startswith("chanceof")]
    return route_weather.drop(columns=chance_cols)


def dedup_traffic(traffic_df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate traffic rows (route_id, date, hour)."""
    return traffic_df.drop_duplicates(subset=["route_id", "date", "hour"], keep="first")


# ---------------------------------------------------------------------------
# Orchestration helper
# ---------------------------------------------------------------------------

def preprocess_all(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """
    Run the full preprocessing pipeline on all tables.

    Steps
    -----
    1. Cast datetime columns.
    2. Deduplicate weather, route_weather, and traffic tables.
    3. Add ``custom_date`` to weather_df and traffic_df.

    Parameters
    ----------
    tables : dict
        Raw tables from data_loader (mutated copies are returned).

    Returns
    -------
    dict[str, pd.DataFrame]
        Cleaned tables with the same keys.
    """
    tables = cast_datetimes(tables)

    tables["weather_df"] = dedup_weather(tables["weather_df"])
    tables["weather_df"] = build_custom_datetime(
        tables["weather_df"], date_col="date", hour_col="hour"
    )

    tables["route_weather"] = dedup_route_weather(tables["route_weather"])

    tables["traffic_df"] = dedup_traffic(tables["traffic_df"])
    tables["traffic_df"] = build_custom_datetime(
        tables["traffic_df"], date_col="date", hour_col="hour"
    )

    print("[preprocessing] All tables cleaned.")
    for name, df in tables.items():
        print(f"  {name}: {df.shape}")

    return tables
