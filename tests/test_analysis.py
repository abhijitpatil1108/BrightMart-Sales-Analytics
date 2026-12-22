"""Self-check tests for PART 2. Run:  pytest tests/test_analysis.py -v"""
import pandas as pd
import pytest

from src.analysis import (
    build_sales_table,
    category_summary,
    clean_customers,
    clean_orders,
    compute_kpis,
    load_data,
    monthly_revenue,
    top_customers,
    top_products,
)


@pytest.fixture(scope="module")
def raw():
    return load_data()


@pytest.fixture(scope="module")
def sales(raw):
    return build_sales_table(clean_orders(raw["orders"]), clean_customers(raw["customers"]), raw["products"])


def test_load_data(raw):
    assert set(raw) == {"customers", "products", "orders"}
    assert all(isinstance(df, pd.DataFrame) and len(df) > 0 for df in raw.values())


def test_clean_orders(raw):
    orders = clean_orders(raw["orders"])
    assert orders.duplicated().sum() == 0
    assert orders["quantity"].isna().sum() == 0
    assert pd.api.types.is_integer_dtype(orders["quantity"])
    assert pd.api.types.is_datetime64_any_dtype(orders["order_date"])
    assert len(orders) < len(raw["orders"])  # duplicates were removed
    assert raw["orders"]["quantity"].isna().sum() > 0  # the original must NOT be modified


def test_clean_customers(raw):
    customers = clean_customers(raw["customers"])
    assert len(customers) == len(raw["customers"])
    cities = set(customers["city"])
    assert all(c == c.strip() and c == c.title() for c in cities)
    assert len(cities) == 7
    valid = customers["email"].dropna()
    assert valid.str.contains("@").all()
    assert customers["email"].isna().sum() > 0  # bad emails became NaN


def test_build_sales_table(sales, raw):
    for col in ["product_name", "category", "unit_price", "customer_name", "city", "revenue", "month"]:
        assert col in sales.columns, f"missing column {col}"
    expected = (sales["quantity"] * sales["unit_price"] * (1 - sales["discount"])).round(2)
    assert (sales["revenue"] - expected).abs().max() < 0.01
    assert sales["month"].str.match(r"^\d{4}-\d{2}$").all()


def test_kpis_are_consistent(sales):
    kpis = compute_kpis(sales)
    assert set(kpis) == {"total_revenue", "total_orders", "avg_order_value", "unique_customers", "cancellation_rate"}
    assert abs(kpis["avg_order_value"] - kpis["total_revenue"] / kpis["total_orders"]) < 0.01
    assert 0 < kpis["cancellation_rate"] < 100
    # monthly revenue must add up to the KPI total
    assert abs(monthly_revenue(sales)["revenue"].sum() - kpis["total_revenue"]) < 1


def test_monthly_revenue(sales):
    monthly = monthly_revenue(sales)
    assert list(monthly.columns) == ["month", "revenue"]
    assert len(monthly) == 12
    assert monthly["month"].is_monotonic_increasing


def test_top_products(sales):
    top = top_products(sales, n=3)
    assert list(top.columns) == ["product_name", "category", "units_sold", "revenue"]
    assert len(top) == 3
    assert top["revenue"].is_monotonic_decreasing


def test_category_summary(sales):
    cats = category_summary(sales)
    assert list(cats.columns) == ["category", "orders", "units_sold", "revenue", "revenue_share_pct"]
    assert len(cats) == 5
    assert abs(cats["revenue_share_pct"].sum() - 100) < 0.1


def test_top_customers(sales):
    top = top_customers(sales, n=10)
    assert list(top.columns) == ["customer_id", "customer_name", "city", "orders", "revenue"]
    assert len(top) == 10
    assert top["revenue"].is_monotonic_decreasing
