"""Self-check tests for PARTS 4, 5 and 6. Run:  pytest tests/test_report_and_app.py -v"""
from pathlib import Path

import pytest

from src.analysis import build_sales_table, clean_customers, clean_orders, load_data
from src.charts import generate_all_charts
from src.report import TEMPLATE_DIR, build_report_context, render_report

PNG_MAGIC = b"\x89PNG"
CHART_NAMES = {"monthly_revenue", "category_revenue", "order_value_distribution", "top_customers"}


@pytest.fixture(scope="module")
def sales():
    raw = load_data()
    return build_sales_table(clean_orders(raw["orders"]), clean_customers(raw["customers"]), raw["products"])


@pytest.fixture(scope="module")
def charts(sales, tmp_path_factory):
    return generate_all_charts(sales, tmp_path_factory.mktemp("figs"))


# ---- Part 4 ------------------------------------------------------------- #
def test_charts_are_pngs(charts):
    assert set(charts) == CHART_NAMES
    for path in charts.values():
        data = Path(path).read_bytes()
        assert data[:4] == PNG_MAGIC and len(data) > 5_000


# ---- Part 5 ------------------------------------------------------------- #
def test_report_context(sales, charts):
    ctx = build_report_context(sales, charts)
    for key in ["report_title", "generated_on", "prepared_by", "kpis", "top_products",
                "category_summary", "top_customers", "charts", "insights"]:
        assert key in ctx, f"missing context key {key}"
    assert set(ctx["charts"]) == CHART_NAMES
    assert len(ctx["insights"]) >= 3
    assert isinstance(ctx["top_products"], list) and isinstance(ctx["top_products"][0], dict)


def test_render_report(sales, charts, tmp_path):
    out = tmp_path / "report.html"
    html = render_report(build_report_context(sales, charts), TEMPLATE_DIR, out)
    assert out.exists()
    assert "{{" not in html and "data:image/png;base64," in html
    assert html.count("<tr>") >= 1 + 5 + 1 + 5 + 1 + 10  # header + body rows of the 3 tables


# ---- Part 6 ------------------------------------------------------------- #
@pytest.fixture(scope="module")
def client():
    from app.app import create_app

    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json() == {"status": "ok"}


def test_api_kpis(client):
    r = client.get("/api/kpis")
    assert r.status_code == 200
    assert {"total_revenue", "total_orders", "avg_order_value"} <= set(r.get_json())


def test_api_top_products(client):
    r = client.get("/api/top-products?n=3")
    assert r.status_code == 200 and len(r.get_json()) == 3
    assert client.get("/api/top-products?n=abc").status_code == 400


def test_api_monthly_revenue(client):
    r = client.get("/api/monthly-revenue")
    assert r.status_code == 200 and len(r.get_json()) == 12


def test_home_page_shows_report(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"<html" in r.data and b"data:image/png;base64," in r.data
