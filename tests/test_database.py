"""Self-check tests for PART 3. Run:  pytest tests/test_database.py -v"""
import sqlite3
from pathlib import Path

import pytest

from src.analysis import build_sales_table, clean_customers, clean_orders, compute_kpis, load_data
from src.database import create_database, load_queries, run_query

ROOT = Path(__file__).resolve().parent.parent

EXPECTED_COLUMNS = {
    "q1_customers_per_segment": ["segment", "customer_count"],
    "q2_total_valid_revenue": ["total_revenue"],
    "q3_top_5_products": ["product_name", "category", "revenue"],
    "q4_monthly_revenue": ["month", "revenue"],
    "q5_orders_by_status": ["status", "order_count"],
    "q6_customers_without_orders": ["customer_id", "customer_name"],
    "q7_top_10_customers": ["customer_id", "customer_name", "order_count", "total_spent"],
    "q8_cities_with_many_orders": ["city", "order_count"],
    "q9_products_above_avg_price": ["product_name", "category", "unit_price"],
}


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    path = tmp_path_factory.mktemp("db") / "test.db"
    create_database(path)
    return path


@pytest.fixture(scope="module")
def queries():
    return load_queries(ROOT / "sql" / "queries.sql")


def test_tables_created(db):
    tables = set(run_query(db, "SELECT name FROM sqlite_master WHERE type='table'")["name"])
    assert {"customers", "products", "orders"} <= tables
    # the database must contain CLEANED data (no duplicate orders)
    n = run_query(db, "SELECT COUNT(*) AS n FROM orders")["n"][0]
    assert n == run_query(db, "SELECT COUNT(DISTINCT order_id) AS n FROM orders")["n"][0]


@pytest.mark.parametrize("name, columns", EXPECTED_COLUMNS.items())
def test_query_columns(db, queries, name, columns):
    assert name in queries, f"query '{name}' not found in sql/queries.sql"
    result = run_query(db, queries[name])
    assert list(result.columns) == columns
    assert len(result) > 0


def test_sql_matches_pandas(db, queries):
    raw = load_data()
    sales = build_sales_table(clean_orders(raw["orders"]), clean_customers(raw["customers"]), raw["products"])
    sql_total = run_query(db, queries["q2_total_valid_revenue"])["total_revenue"][0]
    assert abs(sql_total - compute_kpis(sales)["total_revenue"]) < 1
    assert len(run_query(db, queries["q3_top_5_products"])) == 5
    assert len(run_query(db, queries["q4_monthly_revenue"])) == 12


def test_crud_script(tmp_path):
    path = tmp_path / "crud.db"
    create_database(path)
    script = (ROOT / "sql" / "crud.sql").read_text(encoding="utf-8")
    with sqlite3.connect(path) as conn:
        conn.executescript(script)
    assert run_query(path, "SELECT COUNT(*) AS n FROM products")["n"][0] == 26
    price = run_query(path, "SELECT unit_price FROM products WHERE product_name = 'Wireless Mouse'")["unit_price"][0]
    assert abs(price - 878.9) < 0.01
    assert run_query(path, "SELECT COUNT(*) AS n FROM customers WHERE customer_id = 'C201'")["n"][0] == 1
    assert run_query(path, "SELECT COUNT(*) AS n FROM orders WHERE status = 'Cancelled'")["n"][0] == 0
