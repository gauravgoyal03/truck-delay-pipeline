"""
eda_utils.py
------------
Reusable EDA helper functions used in the analysis notebook.
All functions accept a DataFrame and keyword overrides; they display
plots inline (Jupyter-friendly) and return axes for further composition.
"""

from __future__ import annotations

import warnings
from typing import Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", 500)

# Consistent colour palette
PALETTE = "muted"
FIG_SIZE = (10, 5)


# ---------------------------------------------------------------------------
# Univariate
# ---------------------------------------------------------------------------

def plot_distributions(
    df: pd.DataFrame,
    cols: Sequence[str],
    bins: int = 30,
    figsize: tuple = FIG_SIZE,
) -> None:
    """
    Plot histogram + KDE for each numerical column.

    Parameters
    ----------
    df     : DataFrame containing the columns.
    cols   : List of column names to visualise.
    bins   : Number of histogram bins.
    figsize: Figure size per subplot.
    """
    for col in cols:
        fig, ax = plt.subplots(figsize=figsize)
        sns.histplot(df[col].dropna(), bins=bins, kde=True, ax=ax, color="steelblue")
        ax.set_title(f"Distribution — {col}", fontsize=13, pad=10)
        ax.set_xlabel(col)
        ax.set_ylabel("Count")
        plt.tight_layout()
        plt.show()


def plot_boxplots(
    df: pd.DataFrame,
    cols: Sequence[str],
    figsize: tuple = FIG_SIZE,
) -> None:
    """Plot a horizontal box plot for each numerical column."""
    for col in cols:
        fig, ax = plt.subplots(figsize=figsize)
        sns.boxplot(x=df[col].dropna(), ax=ax, color="steelblue")
        ax.set_title(f"Boxplot — {col}", fontsize=13, pad=10)
        ax.set_xlabel(col)
        plt.tight_layout()
        plt.show()


def plot_value_counts(
    df: pd.DataFrame,
    col: str,
    title: str | None = None,
    figsize: tuple = FIG_SIZE,
) -> None:
    """Bar chart of value counts for a categorical column."""
    counts = df[col].value_counts()
    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(x=counts.index.astype(str), y=counts.values, ax=ax, palette=PALETTE)
    ax.set_title(title or f"Value Counts — {col}", fontsize=13, pad=10)
    ax.set_xlabel(col)
    ax.set_ylabel("Count")
    for bar in ax.patches:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + counts.values.max() * 0.01,
            f"{int(bar.get_height()):,}",
            ha="center", va="bottom", fontsize=9,
        )
    plt.tight_layout()
    plt.show()


# ---------------------------------------------------------------------------
# Bivariate
# ---------------------------------------------------------------------------

def plot_scatter(
    df: pd.DataFrame,
    x: str,
    y: str,
    hue: str | None = None,
    title: str | None = None,
    figsize: tuple = FIG_SIZE,
) -> None:
    """Scatter plot with optional hue grouping."""
    fig, ax = plt.subplots(figsize=figsize)
    sns.scatterplot(data=df, x=x, y=y, hue=hue, alpha=0.6, ax=ax, palette=PALETTE)
    ax.set_title(title or f"{y} vs {x}", fontsize=13, pad=10)
    plt.tight_layout()
    plt.show()


def plot_correlation_heatmap(
    df: pd.DataFrame,
    cols: Sequence[str] | None = None,
    figsize: tuple = (12, 8),
) -> None:
    """
    Heatmap of Pearson correlations for numeric columns.

    Parameters
    ----------
    cols : subset of columns to include; defaults to all numeric columns.
    """
    subset = df[cols] if cols else df.select_dtypes(include=np.number)
    corr = subset.corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(
        corr, mask=mask, annot=True, fmt=".2f",
        cmap="coolwarm", center=0,
        linewidths=0.5, ax=ax,
    )
    ax.set_title("Correlation Matrix", fontsize=13, pad=10)
    plt.tight_layout()
    plt.show()


# ---------------------------------------------------------------------------
# Missing data
# ---------------------------------------------------------------------------

def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return a DataFrame summarising null counts and percentages,
    sorted descending.
    """
    total = df.isnull().sum()
    pct = (total / len(df) * 100).round(2)
    summary = (
        pd.DataFrame({"missing_count": total, "missing_pct": pct})
        .query("missing_count > 0")
        .sort_values("missing_pct", ascending=False)
    )
    return summary


def plot_missing(df: pd.DataFrame, figsize: tuple = (10, 6)) -> None:
    """Bar chart of columns with missing values."""
    summary = missing_summary(df)
    if summary.empty:
        print("No missing values.")
        return

    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        y=summary.index, x=summary["missing_pct"],
        palette="Reds_r", ax=ax
    )
    ax.set_title("Missing Values (%)", fontsize=13, pad=10)
    ax.set_xlabel("% Missing")
    ax.set_ylabel("")
    plt.tight_layout()
    plt.show()


# ---------------------------------------------------------------------------
# Class balance
# ---------------------------------------------------------------------------

def plot_class_balance(
    df: pd.DataFrame,
    target_col: str = "delay",
    figsize: tuple = (6, 4),
) -> None:
    """Pie chart + count for the binary target column."""
    counts = df[target_col].value_counts()
    labels = {0: "On Time", 1: "Delayed"}

    fig, axes = plt.subplots(1, 2, figsize=figsize)
    axes[0].pie(
        counts.values,
        labels=[labels.get(k, str(k)) for k in counts.index],
        autopct="%1.1f%%",
        startangle=90,
        colors=["#4CAF50", "#F44336"],
    )
    axes[0].set_title("Class Balance")

    sns.barplot(
        x=[labels.get(k, str(k)) for k in counts.index],
        y=counts.values,
        palette=["#4CAF50", "#F44336"],
        ax=axes[1],
    )
    axes[1].set_ylabel("Count")
    axes[1].set_title("Delay Distribution")
    plt.tight_layout()
    plt.show()
