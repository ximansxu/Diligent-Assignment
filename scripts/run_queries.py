from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
from docx import Document


DB_PATH = Path("ecom.db")
REPORT_DIR = Path("reports")
REPORT_PATH = REPORT_DIR / "query_results.docx"


QUERY_RECENT_ORDERS = """
SELECT
    u.name AS user_name,
    p.product_name,
    oi.quantity,
    o.order_date,
    o.total_amount,
    pay.payment_method,
    pay.status AS payment_status
FROM orders o
JOIN users u ON o.user_id = u.user_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN payments pay ON pay.order_id = o.order_id
ORDER BY datetime(o.order_date) DESC;
"""


QUERY_TOP_CUSTOMERS = """
SELECT
    u.name AS user_name,
    SUM(o.total_amount) AS total_spent
FROM users u
JOIN orders o ON o.user_id = u.user_id
GROUP BY u.user_id, u.name
ORDER BY total_spent DESC
LIMIT 5;
"""


def fetch_dataframe(query: str) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as connection:
        return pd.read_sql_query(query, connection)


def add_query_section(document: Document, title: str, query: str, df: pd.DataFrame) -> None:
    document.add_heading(title, level=2)
    document.add_paragraph("SQL Query:")
    document.add_paragraph(query.strip(), style="Quote")
    document.add_paragraph("Output:")
    if df.empty:
        document.add_paragraph("(No rows returned)")
        return

    table = document.add_table(rows=1, cols=len(df.columns))
    header_cells = table.rows[0].cells
    for idx, column in enumerate(df.columns):
        header_cells[idx].text = column

    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for idx, value in enumerate(row):
            row_cells[idx].text = "" if pd.isna(value) else str(value)
    document.add_paragraph()


def print_dataframe(title: str, df: pd.DataFrame) -> None:
    print(f"--- {title} ---")
    if df.empty:
        print("(No rows returned)")
    else:
        print(df.to_string(index=False))
    print()


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH.resolve()}")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    recent_orders_df = fetch_dataframe(QUERY_RECENT_ORDERS)
    top_customers_df = fetch_dataframe(QUERY_TOP_CUSTOMERS)

    print_dataframe("Recent Orders (Most Recent First)", recent_orders_df.head(10))
    print_dataframe("Top 5 Customers by Total Spending", top_customers_df)

    document = Document()
    document.add_heading("E-commerce Query Results", level=1)
    add_query_section(
        document,
        "Recent Orders (Most Recent First)",
        QUERY_RECENT_ORDERS,
        recent_orders_df.head(10),
    )
    add_query_section(
        document,
        "Top 5 Customers by Total Spending",
        QUERY_TOP_CUSTOMERS,
        top_customers_df,
    )
    document.save(REPORT_PATH)
    print(f"[INFO] Report saved to {REPORT_PATH.resolve()}")


if __name__ == "__main__":
    main()

