
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Dict, Union

import pandas as pd

from src.analysis import DATA_DIR, clean_customers, clean_orders, load_data

PathLike = Union[str, Path]

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "brightmart.db"
QUERIES_FILE = ROOT / "sql" / "queries.sql"


def create_database(
    db_path: PathLike = DB_PATH,
    data_dir: PathLike = DATA_DIR
) -> Path:
    """
    Create a SQLite database with cleaned customers,
    products and orders data.
    """

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    data = load_data(data_dir)

    customers = clean_customers(data["customers"])
    orders = clean_orders(data["orders"])
    products = data["products"].copy()

    # Convert dates into YYYY-MM-DD format.
    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"], errors="coerce"
    ).dt.strftime("%Y-%m-%d")

    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    ).dt.strftime("%Y-%m-%d")

    # Save data into SQLite database.
    with sqlite3.connect(db_path) as conn:
        customers.to_sql(
            "customers", conn, if_exists="replace", index=False
        )

        products.to_sql(
            "products", conn, if_exists="replace", index=False
        )

        orders.to_sql(
            "orders", conn, if_exists="replace", index=False
        )

    return db_path


def run_query(db_path: PathLike, sql: str) -> pd.DataFrame:
    """
    Run a SQL SELECT query and return the result as a DataFrame.
    """

    with sqlite3.connect(db_path) as conn:
        result = pd.read_sql_query(sql, conn)

    return result


def load_queries(sql_file: PathLike = QUERIES_FILE) -> Dict[str, str]:
    """
    Load named SQL queries from queries.sql.
    """

    text = Path(sql_file).read_text(encoding="utf-8")

    parts = re.split(
        r"^--\s*name:\s*(\w+)\s*$",
        text,
        flags=re.MULTILINE
    )

    return {
        parts[i]: parts[i + 1].strip()
        for i in range(1, len(parts), 2)
    }
