
from __future__ import annotations

import base64
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape

from src.analysis import (
    category_summary,
    compute_kpis,
    load_sales,
    monthly_revenue,
    top_customers,
    top_products,
)
from src.charts import FIG_DIR, generate_all_charts

PathLike = Union[str, Path]

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = ROOT / "templates"
TEMPLATE_NAME = "report_template.html"
OUTPUT_PATH = ROOT / "reports" / "sales_report.html"
PREPARED_BY = "Abhijit Patil"


def image_to_base64(path: PathLike) -> str:
    """Convert a PNG image into a base64 string."""

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("ascii")


def generate_insights(sales: pd.DataFrame) -> List[str]:
    """Generate business insights from the sales data."""

    monthly = monthly_revenue(sales)
    categories = category_summary(sales)
    products = top_products(sales, n=1)
    customers = top_customers(sales, n=1)

    insights = []

    if not monthly.empty:
        best_month = monthly.loc[monthly["revenue"].idxmax()]
        insights.append(
            f"{best_month['month']} was the best month with "
            f"₹{best_month['revenue']:,.2f} revenue."
        )
    else:
        insights.append("There was no valid monthly sales revenue.")

    if not products.empty:
        best_product = products.iloc[0]
        insights.append(
            f"{best_product['product_name']} was the top-selling "
            f"product by revenue, generating "
            f"₹{best_product['revenue']:,.2f}."
        )
    else:
        insights.append("No valid product sales were recorded.")

    if not categories.empty:
        best_category = categories.iloc[0]
        insights.append(
            f"{best_category['category']} was the leading category "
            f"with {best_category['revenue_share_pct']:.2f}% "
            f"of total revenue."
        )
    else:
        insights.append("No category revenue data was available.")

    if not customers.empty:
        best_customer = customers.iloc[0]
        insights.append(
            f"{best_customer['customer_name']} from "
            f"{best_customer['city']} was the top customer with "
            f"₹{best_customer['revenue']:,.2f} revenue."
        )
    else:
        insights.append("No valid customer sales were recorded.")

    return insights


def build_report_context(
    sales: pd.DataFrame,
    chart_paths: Dict[str, Path]
) -> Dict[str, Any]:
    """Build all data required by the HTML report template."""

    kpis = compute_kpis(sales)

    products = top_products(sales, n=5)
    categories = category_summary(sales)
    customers = top_customers(sales, n=10)

    charts = {
        name: image_to_base64(path)
        for name, path in chart_paths.items()
    }

    context = {
        "report_title": "BrightMart Sales Analytics Report",
        "generated_on": datetime.now().strftime("%d %b %Y, %H:%M"),
        "prepared_by": PREPARED_BY,
        "kpis": kpis,
        "top_products": products.to_dict(orient="records"),
        "category_summary": categories.to_dict(orient="records"),
        "top_customers": customers.to_dict(orient="records"),
        "charts": charts,
        "insights": generate_insights(sales),
    }

    return context


def render_report(
    context: Dict[str, Any],
    template_dir: PathLike = TEMPLATE_DIR,
    output_path: Optional[PathLike] = None,
) -> str:
    """Render the HTML report using Jinja2."""

    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(["html"])
    )

    template = env.get_template(TEMPLATE_NAME)

    html = template.render(**context)

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")

    return html


def main() -> Path:
    """Generate charts and the final HTML report."""

    sales = load_sales()

    charts = generate_all_charts(sales, FIG_DIR)

    context = build_report_context(sales, charts)

    render_report(
        context,
        TEMPLATE_DIR,
        OUTPUT_PATH
    )

    print(f"Report written to {OUTPUT_PATH}")

    return OUTPUT_PATH


if __name__ == "__main__":
    main()
