
from __future__ import annotations

import os
import tempfile
from functools import lru_cache

from flask import Flask, jsonify, request

from src.analysis import (
    compute_kpis,
    load_sales,
    monthly_revenue,
    top_products,
)

from src.report import (
    build_report_context,
    render_report,
    TEMPLATE_DIR,
)

from src.charts import generate_all_charts


@lru_cache(maxsize=1)
def get_sales():
    """Load and clean the data once per server process."""
    return load_sales()


@lru_cache(maxsize=1)
def get_report_html():
    """Generate and cache the HTML report."""

    sales = get_sales()

    with tempfile.TemporaryDirectory() as temp_dir:
        chart_paths = generate_all_charts(sales, temp_dir)

        context = build_report_context(sales, chart_paths)

        html = render_report(
            context,
            TEMPLATE_DIR
        )

    return html


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def home():
        return get_report_html()

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/kpis")
    def api_kpis():
        sales = get_sales()
        kpis = compute_kpis(sales)

        return jsonify(kpis)

    @app.get("/api/top-products")
    def api_top_products():
        n_value = request.args.get("n", "5")

        try:
            n = int(n_value)
        except (ValueError, TypeError):
            return jsonify(
                error="n must be an integer between 1 and 25"
            ), 400

        if n < 1 or n > 25:
            return jsonify(
                error="n must be an integer between 1 and 25"
            ), 400

        sales = get_sales()
        products = top_products(sales, n=n)

        return jsonify(products.to_dict(orient="records"))

    @app.get("/api/monthly-revenue")
    def api_monthly_revenue():
        sales = get_sales()
        monthly = monthly_revenue(sales)

        return jsonify(monthly.to_dict(orient="records"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )
