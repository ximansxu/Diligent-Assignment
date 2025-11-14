from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


DATA_DIR = Path("data")
DB_PATH = Path("ecom.db")


TABLE_SCHEMAS: dict[str, str] = {
    "users": """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            city TEXT NOT NULL
        )
    """,
    "products": """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """,
    "order_items": """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """,
    "payments": """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """,
}


CSV_FILES: dict[str, str] = {
    "users": "users.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv",
    "payments": "payments.csv",
}


def table_exists(cursor: sqlite3.Cursor, table_name: str) -> bool:
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (table_name,)
    )
    return cursor.fetchone() is not None


def create_tables(cursor: sqlite3.Cursor) -> None:
    for table_name, schema in TABLE_SCHEMAS.items():
        if table_exists(cursor, table_name):
            print(f"[INFO] Table '{table_name}' already exists. Skipping creation.")
            continue
        print(f"[INFO] Creating table '{table_name}'.")
        cursor.execute(schema)


def load_dataframe(table_name: str, filename: str) -> pd.DataFrame:
    csv_path = DATA_DIR / filename
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file for '{table_name}' not found at {csv_path}")
    print(f"[INFO] Loading data for '{table_name}' from {csv_path}.")
    df = pd.read_csv(csv_path)
    if df.empty:
        print(f"[WARNING] CSV file for '{table_name}' is empty.")
    return df


def insert_data(cursor: sqlite3.Cursor, table_name: str, df: pd.DataFrame) -> None:
    if df.empty:
        print(f"[INFO] No records to insert into '{table_name}'.")
        return

    placeholders = ", ".join(["?"] * len(df.columns))
    columns = ", ".join(df.columns)
    insert_sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

    print(f"[INFO] Inserting {len(df)} records into '{table_name}'.")
    cursor.executemany(insert_sql, df.itertuples(index=False, name=None))


def ingest() -> None:
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found at {DATA_DIR.resolve()}")

    connection = sqlite3.connect(DB_PATH)
    try:
        cursor = connection.cursor()
        print(f"[INFO] Connected to database at {DB_PATH.resolve()}.")

        create_tables(cursor)

        for table_name, filename in CSV_FILES.items():
            df = load_dataframe(table_name, filename)
            insert_data(cursor, table_name, df)

        connection.commit()
        print("Data Ingested Successfully")
    except Exception as exc:
        connection.rollback()
        print(f"[ERROR] Data ingestion failed: {exc}")
        raise
    finally:
        connection.close()
        print("[INFO] Database connection closed.")


if __name__ == "__main__":
    try:
        ingest()
    except Exception:
        pass

