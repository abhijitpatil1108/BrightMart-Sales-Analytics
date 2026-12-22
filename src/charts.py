
"""
PART 4 — Visualization using Matplotlib
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Union

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from src.analysis import (
    category_summary,
    monthly_revenue,
    top_customers,
    valid_sales,
)

PathLike = Union[str, Path]

FIG_DIR = Path(__file__).resolve().parent.parent / "reports" / "figures"


def _save(fig: plt.Figure, out_path: PathLike) -> Path:
    """Save a figure as PNG, close it, and return the path."""

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)

    return out_path


def _get_column(df: pd.DataFrame, candidates: list) -> str:
    """Find a column using possible column names."""

    for column in candidates:
        if column in df.columns:
            return column

    raise ValueError(
        f"Expected one of {candidates}, but found {list(df.columns)}"
    )


def plot_monthly_revenue(
    monthly: pd.DataFrame,
    out_path: PathLike
) -> Path:
    """LINE chart of revenue per month."""

    month_col = _get_column(monthly, ["month", "order_month"])
    revenue_col = _get_column(monthly, ["revenue", "total_revenue"])

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        monthly[month_col].astype(str),
        monthly[revenue_col],
        marker="o",
        linewidth=2
    )

    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (₹)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(True, alpha=0.3)

    return _save(fig, out_path)


def plot_category_revenue(
    categories: pd.DataFrame,
    out_path: PathLike
) -> Path:
    """BAR chart of revenue per category."""

    category_col = _get_column(categories, ["category"])
    revenue_col = _get_column(categories, ["revenue", "total_revenue"])

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(
        categories[category_col].astype(str),
        categories[revenue_col]
    )

    ax.set_title("Revenue by Product Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Revenue (₹)")
    ax.tick_params(axis="x", rotation=30)

    return _save(fig, out_path)


def plot_order_value_distribution(
    sales: pd.DataFrame,
    out_path: PathLike
) -> Path:
    """HISTOGRAM of revenue for each valid order."""

    sales = valid_sales(sales)

    revenue_col = _get_column(sales, ["revenue"])

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.hist(
        sales[revenue_col].dropna(),
        bins=20,
        edgecolor="black"
    )

    ax.set_title("Order Value Distribution")
    ax.set_xlabel("Order Value (₹)")
    ax.set_ylabel("Number of Orders")

    return _save(fig, out_path)


def plot_top_customers(
    customers: pd.DataFrame,
    out_path: PathLike
) -> Path:
    """HORIZONTAL BAR chart of top customers by revenue."""

    name_col = _get_column(
        customers,
        ["customer_name", "customer_id"]
    )

    revenue_col = _get_column(
        customers,
        ["revenue", "total_spent", "total_revenue"]
    )

    customers = customers.nlargest(10, revenue_col)
    customers = customers.sort_values(revenue_col, ascending=True)

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.barh(
        customers[name_col].astype(str),
        customers[revenue_col]
    )

    ax.set_title("Top 10 Customers by Revenue")
    ax.set_xlabel("Revenue (₹)")
    ax.set_ylabel("Customer")

    return _save(fig, out_path)


def generate_all_charts(
    sales: pd.DataFrame,
    out_dir: PathLike = FIG_DIR
) -> Dict[str, Path]:
    """
    Generate all four charts and return their file paths.
    """

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    monthly = monthly_revenue(sales)
    categories = category_summary(sales)
    customers = top_customers(sales)

    return {
        "monthly_revenue": plot_monthly_revenue(
            monthly,
            out_dir / "monthly_revenue.png"
        ),

        "category_revenue": plot_category_revenue(
            categories,
            out_dir / "category_revenue.png"
        ),

        "order_value_distribution": plot_order_value_distribution(
            sales,
            out_dir / "order_value_distribution.png"
        ),

        "top_customers": plot_top_customers(
            customers,
            out_dir / "top_customers.png"
        ),
    }


if __name__ == "__main__":
    from src.analysis import load_sales

    for name, path in generate_all_charts(load_sales()).items():
        print(f"{name}: {path}")
