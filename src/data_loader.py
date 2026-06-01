"""
data_loader.py
--------------
Loads truck-delay data from either:
  - AWS RDS databases (PostgreSQL + MySQL)  [cloud mode]
  - Local CSV files                          [local/demo mode]

Usage (local):
    from src.data_loader import load_all_local
    tables = load_all_local("data/")

Usage (cloud):
    from src.data_loader import load_all_from_rds
    tables = load_all_from_rds(pg_config, mysql_config)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

import pandas as pd


# ---------------------------------------------------------------------------
# Config dataclasses
# ---------------------------------------------------------------------------

@dataclass
class PostgresConfig:
    host: str
    database: str
    user: str
    password: str
    port: int = 5432


@dataclass
class MySQLConfig:
    host: str
    database: str
    user: str
    password: str
    port: int = 3306


# ---------------------------------------------------------------------------
# Cloud loaders
# ---------------------------------------------------------------------------

def _pg_connection(cfg: PostgresConfig):
    """Return a live psycopg2 connection."""
    try:
        import psycopg2  # type: ignore
    except ImportError as exc:
        raise ImportError("psycopg2 is required for cloud mode: pip install psycopg2") from exc

    return psycopg2.connect(
        host=cfg.host,
        database=cfg.database,
        user=cfg.user,
        password=cfg.password,
        port=cfg.port,
    )


def _mysql_connection(cfg: MySQLConfig):
    """Return a live PyMySQL connection."""
    try:
        import pymysql  # type: ignore
    except ImportError as exc:
        raise ImportError("pymysql is required for cloud mode: pip install pymysql") from exc

    return pymysql.connect(
        host=cfg.host,
        database=cfg.database,
        user=cfg.user,
        password=cfg.password,
        port=cfg.port,
    )


def load_all_from_rds(
    pg_cfg: PostgresConfig,
    mysql_cfg: MySQLConfig,
) -> dict[str, pd.DataFrame]:
    """
    Fetch all tables from AWS RDS instances.

    Returns a dict keyed by table name:
        routes_df, route_weather, drivers_df, trucks_df,
        traffic_df, schedule_df, weather_df
    """
    pg_conn = _pg_connection(pg_cfg)
    my_conn = _mysql_connection(mysql_cfg)

    tables: dict[str, pd.DataFrame] = {}

    # PostgreSQL tables
    tables["routes_df"] = pd.read_sql("SELECT * FROM routes_details", pg_conn)
    tables["route_weather"] = pd.read_sql("SELECT * FROM routes_weather", pg_conn)

    # MySQL tables
    tables["drivers_df"] = pd.read_sql("SELECT * FROM drivers_details", my_conn)
    tables["trucks_df"] = pd.read_sql("SELECT * FROM truck_details", my_conn)
    tables["traffic_df"] = pd.read_sql("SELECT * FROM traffic_details", my_conn)
    tables["schedule_df"] = pd.read_sql("SELECT * FROM truck_schedule_data", my_conn)
    tables["weather_df"] = pd.read_sql("SELECT * FROM city_weather", my_conn)

    pg_conn.close()
    my_conn.close()

    print(f"[data_loader] Loaded {len(tables)} tables from RDS.")
    for name, df in tables.items():
        print(f"  {name}: {df.shape}")

    return tables


# ---------------------------------------------------------------------------
# Local CSV loader (no AWS needed)
# ---------------------------------------------------------------------------

# Maps logical name → expected CSV filename
_CSV_MAP = {
    "routes_df": "routes_table.csv",
    "route_weather": "routes_weather.csv",
    "drivers_df": "drivers_table.csv",
    "trucks_df": "trucks_table.csv",
    "traffic_df": "traffic_table.csv",
    "schedule_df": "truck_schedule_table.csv",
    "weather_df": "city_weather.csv",
}


def load_all_local(data_dir: str = "data/") -> dict[str, pd.DataFrame]:
    """
    Load all tables from local CSV files.

    Parameters
    ----------
    data_dir : str
        Directory that contains the CSV files listed in _CSV_MAP.
        Defaults to ``data/`` (relative to the project root).

    Returns
    -------
    dict[str, pd.DataFrame]
        Same keys as load_all_from_rds, so downstream code is
        source-agnostic.
    """
    tables: dict[str, pd.DataFrame] = {}

    for logical_name, filename in _CSV_MAP.items():
        csv_path = os.path.join(data_dir, filename)
        if not os.path.exists(csv_path):
            raise FileNotFoundError(
                f"Expected '{csv_path}' for table '{logical_name}'. "
                "Place the training CSVs in the data/ directory or pass "
                "the correct data_dir."
            )
        tables[logical_name] = pd.read_csv(csv_path, low_memory=False)
        print(f"[data_loader] {logical_name}: {tables[logical_name].shape} ← {csv_path}")

    return tables


# ---------------------------------------------------------------------------
# Convenience: auto-detect mode
# ---------------------------------------------------------------------------

def load_all(
    data_dir: Optional[str] = "data/",
    pg_cfg: Optional[PostgresConfig] = None,
    mysql_cfg: Optional[MySQLConfig] = None,
) -> dict[str, pd.DataFrame]:
    """
    Load data from RDS if both configs are provided, otherwise fall back
    to local CSVs.
    """
    if pg_cfg is not None and mysql_cfg is not None:
        print("[data_loader] Cloud mode: loading from AWS RDS.")
        return load_all_from_rds(pg_cfg, mysql_cfg)

    print("[data_loader] Local mode: loading from CSV files.")
    return load_all_local(data_dir or "data/")
