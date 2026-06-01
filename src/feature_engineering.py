"""
feature_engineering.py
-----------------------
Builds the final feature matrix used for model training.

Pipeline
--------
1. Route weather aggregation (6-hour windows)
2. Origin / destination city weather at departure & arrival
3. Traffic density & accident flag per trip
4. Truck & driver join
5. Overnight (is_midnight) flag

All functions take DataFrames and return DataFrames — no global state.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _custom_mode(series: pd.Series):
    """Return the modal value; safe for empty series."""
    modes = series.mode()
    return modes.iloc[0] if not modes.empty else np.nan


def _any_accident(series: pd.Series) -> int:
    """Return 1 if any value in the series equals 1, else 0."""
    return 1 if (series == 1).any() else 0


# ---------------------------------------------------------------------------
# Step 1: Route weather (6-hour windows)
# ---------------------------------------------------------------------------

def build_route_weather_features(
    schedule_df: pd.DataFrame,
    route_weather: pd.DataFrame,
) -> pd.DataFrame:
    """
    For each trip in schedule_df, aggregate route weather observations
    across the trip window (6-hour frequency).

    Returns a DataFrame with one row per trip, indexed by unique_id /
    truck_id / route_id, plus aggregated weather columns.
    """
    schedule_df = schedule_df.copy()
    schedule_df.insert(0, "unique_id", np.arange(len(schedule_df)))

    nearest_6h = schedule_df.copy()
    nearest_6h["estimated_arrival"] = nearest_6h["estimated_arrival"].dt.ceil("6H")
    nearest_6h["departure_date"] = nearest_6h["departure_date"].dt.floor("6H")

    exploded = (
        nearest_6h.assign(
            date=[
                pd.date_range(start, end, freq="6H")
                for start, end in zip(
                    nearest_6h["departure_date"], nearest_6h["estimated_arrival"]
                )
            ]
        ).explode("date", ignore_index=True)
    )

    merged = exploded.merge(route_weather, on=["route_id", "date"], how="left")

    agg = merged.groupby(
        ["unique_id", "truck_id", "route_id"], as_index=False
    ).agg(
        route_avg_temp=("temp", "mean"),
        route_avg_wind_speed=("wind_speed", "mean"),
        route_avg_precip=("precip", "mean"),
        route_avg_humidity=("humidity", "mean"),
        route_avg_visibility=("visibility", "mean"),
        route_avg_pressure=("pressure", "mean"),
        route_description=("description", _custom_mode),
    )

    return schedule_df.merge(agg, on=["unique_id", "truck_id", "route_id"], how="left")


# ---------------------------------------------------------------------------
# Step 2: Origin & destination city weather
# ---------------------------------------------------------------------------

def build_city_weather_features(
    schedule_weather_merge: pd.DataFrame,
    routes_df: pd.DataFrame,
    weather_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Join origin-city weather at departure time and destination-city
    weather at estimated arrival time.

    Parameters
    ----------
    schedule_weather_merge : result of build_route_weather_features
    routes_df              : routes table with origin_id / destination_id
    weather_df             : city weather (already has custom_date column)
    """
    nearest_hour = schedule_weather_merge.copy()
    nearest_hour["estimated_arrival_nearest_hour"] = nearest_hour[
        "estimated_arrival"
    ].dt.round("H")
    nearest_hour["departure_date_nearest_hour"] = nearest_hour[
        "departure_date"
    ].dt.round("H")

    sched_routes = pd.merge(nearest_hour, routes_df, on="route_id", how="left")

    # --- Origin weather ---
    origin_wx = weather_df.drop(columns=["date", "hour"]).copy()
    origin_wx.columns = [
        "origin_id", "departure_date_nearest_hour",
        "origin_temp", "origin_wind_speed", "origin_description",
        "origin_precip", "origin_humidity", "origin_visibility", "origin_pressure",
    ]

    # --- Destination weather ---
    dest_wx = weather_df.drop(columns=["date", "hour"]).copy()
    dest_wx.columns = [
        "destination_id", "estimated_arrival_nearest_hour",
        "destination_temp", "destination_wind_speed", "destination_description",
        "destination_precip", "destination_humidity",
        "destination_visibility", "destination_pressure",
    ]

    result = pd.merge(
        sched_routes, origin_wx,
        on=["origin_id", "departure_date_nearest_hour"], how="left"
    )
    result = pd.merge(
        result, dest_wx,
        on=["destination_id", "estimated_arrival_nearest_hour"], how="left"
    )

    return result


# ---------------------------------------------------------------------------
# Step 3: Traffic features
# ---------------------------------------------------------------------------

def build_traffic_features(
    schedule_df: pd.DataFrame,
    traffic_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    For each trip, aggregate traffic data across the full trip window
    (hourly frequency).

    Returns avg_no_of_vehicles and accident (binary: 1 if any accident).
    """
    nearest_hour = schedule_df.copy()
    nearest_hour["departure_date"] = nearest_hour["departure_date"].dt.round("H")
    nearest_hour["estimated_arrival"] = nearest_hour["estimated_arrival"].dt.round("H")

    exploded = (
        nearest_hour.assign(
            custom_date=[
                pd.date_range(start, end, freq="H")
                for start, end in zip(
                    nearest_hour["departure_date"], nearest_hour["estimated_arrival"]
                )
            ]
        ).explode("custom_date", ignore_index=True)
    )

    merged = exploded.merge(
        traffic_df[["route_id", "custom_date", "no_of_vehicles", "accident"]],
        on=["route_id", "custom_date"], how="left"
    )

    return merged.groupby(
        ["unique_id", "truck_id", "route_id"], as_index=False
    ).agg(
        avg_no_of_vehicles=("no_of_vehicles", "mean"),
        accident=("accident", _any_accident),
    )


# ---------------------------------------------------------------------------
# Step 4: Overnight flag
# ---------------------------------------------------------------------------

def add_is_midnight(df: pd.DataFrame) -> pd.DataFrame:
    """Add ``is_midnight`` = 1 if the trip spans midnight, else 0."""
    df = df.copy()
    df["is_midnight"] = df.apply(
        lambda r: int(r["departure_date"].date() != r["estimated_arrival"].date()),
        axis=1,
    )
    return df


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------

def build_feature_matrix(
    schedule_df: pd.DataFrame,
    route_weather: pd.DataFrame,
    routes_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    traffic_df: pd.DataFrame,
    trucks_df: pd.DataFrame,
    drivers_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Run the complete feature engineering pipeline and return the final
    feature matrix ready for storage / model training.

    Parameters
    ----------
    All tables as returned by preprocessing.preprocess_all().

    Returns
    -------
    pd.DataFrame
        ~50-column feature matrix, one row per scheduled truck trip.
    """
    print("[feature_eng] Step 1/5 — Route weather aggregation …")
    sched_wx = build_route_weather_features(schedule_df, route_weather)

    print("[feature_eng] Step 2/5 — City weather (origin & destination) …")
    origin_dest_wx = build_city_weather_features(sched_wx, routes_df, weather_df)

    print("[feature_eng] Step 3/5 — Traffic features …")
    traffic_feats = build_traffic_features(sched_wx, traffic_df)

    print("[feature_eng] Step 4/5 — Merging all feature sets …")
    merged = origin_dest_wx.merge(
        traffic_feats, on=["unique_id", "truck_id", "route_id"], how="left"
    )
    merged = pd.merge(merged, trucks_df, on="truck_id", how="left")
    merged = pd.merge(
        merged, drivers_df, left_on="truck_id", right_on="vehicle_no", how="left"
    )

    print("[feature_eng] Step 5/5 — Overnight flag …")
    final = add_is_midnight(merged)

    # Sort for time-series consistency
    final = final.sort_values(["estimated_arrival", "unique_id"]).reset_index(drop=True)

    print(f"[feature_eng] Done. Final matrix: {final.shape}")
    return final
