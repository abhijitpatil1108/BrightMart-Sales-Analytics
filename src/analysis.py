
from pathlib import Path
from typing import Dict, Union

import numpy as np
import pandas as pd

from src.python_basics import is_valid_email, normalize_city

VALID_STATUSES = ("Delivered", "Shipped")
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

PathLike = Union[str, Path]


def load_data(data_dir: PathLike = DATA_DIR) -> Dict[str, pd.DataFrame]:
    data_dir = Path(data_dir)
    return {
        "customers": pd.read_csv(data_dir / "customers.csv"),
        "products": pd.read_csv(data_dir / "products.csv"),
        "orders": pd.read_csv(data_dir / "orders.csv")
    }


def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    df = customers.copy()

    df["customer_name"] = df["customer_name"].str.strip()
    df["city"] = df["city"].apply(normalize_city)

    df["email"] = df["email"].str.strip().str.lower()
    df["email"] = df["email"].apply(
        lambda x: x if is_valid_email(x) else np.nan
    )

    df["signup_date"] = pd.to_datetime(
        df["signup_date"], errors="coerce"
    )

    return df


def clean_orders(orders: pd.DataFrame) -> pd.DataFrame:
    df = orders.copy()

    df = df.drop_duplicates()
    df["quantity"] = df["quantity"].fillna(1).astype(int)
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    return df.reset_index(drop=True)


def build_sales_table(orders, customers, products):
    sales = orders.merge(products, on="product_id", how="left")
    sales = sales.merge(customers, on="customer_id", how="left")

    sales["revenue"] = (
        sales["quantity"] *
        sales["unit_price"] *
        (1 - sales["discount"])
    ).round(2)

    # sales["revenue"] = sales["revenue"].where(
    #     sales["status"].isin(VALID_STATUSES), 0
    # )

    sales["month"] = sales["order_date"].dt.strftime("%Y-%m")

    return sales


def valid_sales(sales):
    return sales[sales["status"].isin(VALID_STATUSES)].copy()


def compute_kpis(sales) -> Dict[str, float]:
    valid = valid_sales(sales)

    total_revenue = round(float(valid["revenue"].sum()), 2)
    total_orders = int(valid["order_id"].nunique())

    avg_order_value = (
        round(total_revenue / total_orders, 2)
        if total_orders else 0.0
    )

    unique_customers = int(valid["customer_id"].nunique())

    cancelled = sales["status"].isin(
        ["Cancelled", "Returned"]
    ).sum()

    cancellation_rate = (
        round(float(cancelled / len(sales) * 100), 2)
        if len(sales) else 0.0
    )

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "avg_order_value": avg_order_value,
        "unique_customers": unique_customers,
        "cancellation_rate": cancellation_rate
    }


def monthly_revenue(sales):
    valid = valid_sales(sales)

    result = (
        valid.groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )

    return result[["month", "revenue"]].reset_index(drop=True)


def top_products(sales, n=5):
    valid = valid_sales(sales)

    result = (
        valid.groupby(
            ["product_name", "category"], as_index=False
        )
        .agg(
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum")
        )
        .sort_values("revenue", ascending=False)
        .head(n)
    )

    result["revenue"] = result["revenue"].round(2)

    return result[
        ["product_name", "category", "units_sold", "revenue"]
    ].reset_index(drop=True)


def category_summary(sales):
    valid = valid_sales(sales)

    result = (
        valid.groupby("category", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum")
        )
        .sort_values("revenue", ascending=False)
    )

    total = result["revenue"].sum()

    result["revenue_share_pct"] = (
        result["revenue"] / total * 100
    ).round(2) if total else 0.0

    result["revenue"] = result["revenue"].round(2)

    return result[
        ["category", "orders", "units_sold",
         "revenue", "revenue_share_pct"]
    ].reset_index(drop=True)


def top_customers(sales, n=10):
    valid = valid_sales(sales)

    result = (
        valid.groupby(
            ["customer_id", "customer_name", "city"],
            as_index=False
        )
        .agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum")
        )
        .sort_values("revenue", ascending=False)
        .head(n)
    )

    result["revenue"] = result["revenue"].round(2)

    return result[
        ["customer_id", "customer_name", "city",
         "orders", "revenue"]
    ].reset_index(drop=True)


def load_sales(data_dir: PathLike = DATA_DIR) -> pd.DataFrame:
    """
    Load, clean and combine customers, products and orders
    into one complete sales table.
    """

    data = load_data(data_dir)

    customers = clean_customers(data["customers"])
    orders = clean_orders(data["orders"])
    products = data["products"].copy()

    sales = build_sales_table(
        orders,
        customers,
        products
    )

    return sales

if __name__ == "__main__":
    s = build_sales_table(
        clean_orders(load_data()["orders"]),
        clean_customers(load_data()["customers"]),
        load_data()["products"]
    )
    print(compute_kpis(s))
    print(monthly_revenue(s))
    print(top_products(s))
    print(category_summary(s))
    print(top_customers(s))
