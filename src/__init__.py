"""
truck_delay_pipeline.src
------------------------
Modular source package for the Truck Delay Classification pipeline.

Sub-modules
-----------
data_loader          — Load data from AWS RDS or local CSVs
preprocessing        — Clean and type-cast raw DataFrames
feature_engineering  — Build the final ~50-feature matrix
eda_utils            — Reusable EDA plotting helpers
"""

from .data_loader import load_all, load_all_local, load_all_from_rds
from .preprocessing import preprocess_all
from .feature_engineering import build_feature_matrix

__all__ = [
    "load_all",
    "load_all_local",
    "load_all_from_rds",
    "preprocess_all",
    "build_feature_matrix",
]
