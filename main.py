from __future__ import annotations

import argparse
import csv
import random
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, Sequence


@dataclass(frozen=True)
class Customer:
    customer_id: int
    first_name: str
    last_name: str
    email: str
    status: str


@dataclass(frozen=True)
class Product:
    product_id: int
    name: str
    category: str
    unit_price: float


@dataclass(frozen=True)
class Order:
    order_id: int
    customer_id: int
    product_id: int
    quantity: int
    order_total: float
    ordered_at: datetime


FIRST_NAMES: Sequence[str] = (
    "Olivia",
    "Noah",
    "Emma",
    "Liam",
    "Ava",
    "Elijah",
    "Sophia",
    "Mateo",
    "Isabella",
    "Lucas",
)
LAST_NAMES: Sequence[str] = (
    "Smith",
    "Johnson",
    "Williams",
    "Brown",
    "Jones",
    "Garcia",
    "Miller",
    "Davis",
    "Rodriguez",
    "Martinez",
)
CATEGORIES: Sequence[str] = (
    "Home",
    "Electronics",
    "Apparel",
    "Beauty",
    "Sports",
    "Grocery",
)
STATUSES: Sequence[str] = ("active", "inactive", "vip")


def generate_customers(num_customers: int, seed: random.Random) -> list[Customer]:
    customers: list[Customer] = []
    for customer_id in range(1, num_customers + 1):
        first_name = seed.choice(FIRST_NAMES)
        last_name = seed.choice(LAST_NAMES)
        email = f"{first_name.lower()}.{last_name.lower()}{customer_id}@example.com"
        status = seed.choices(STATUSES, weights=(0.7, 0.2, 0.1), k=1)[0]
        customers.append(
            Customer(
                customer_id=customer_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
                status=status,
            )
        )
    return customers


def generate_products(num_products: int, seed: random.Random) -> list[Product]:
    products: list[Product] = []
    for product_id in range(1, num_products + 1):
        category = seed.choice(CATEGORIES)
        name = f"{category} Item {product_id:03d}"
        base_price = {
            "Home": 24.99,
            "Electronics": 149.99,
            "Apparel": 39.99,
            "Beauty": 19.99,
            "Sports": 59.99,
            "Grocery": 9.99,
        }[category]
        unit_price = round(base_price * seed.uniform(0.8, 1.4), 2)
        products.append(
            Product(
                product_id=product_id,
                name=name,
                category=category,
                unit_price=unit_price,
            )
        )
    return products


def generate_orders(
    num_orders: int,
    customers: Sequence[Customer],
    products: Sequence[Product],
    seed: random.Random,
) -> list[Order]:
    orders: list[Order] = []
    start_date = datetime.utcnow() - timedelta(days=365)
    for order_id in range(1, num_orders + 1):
        customer = seed.choice(customers)
        product = seed.choice(products)
        quantity = seed.randint(1, 5)
        order_total = round(product.unit_price * quantity, 2)
        ordered_at = start_date + timedelta(days=seed.randint(0, 365), minutes=seed.randint(0, 24 * 60))
        orders.append(
            Order(
                order_id=order_id,
                customer_id=customer.customer_id,
                product_id=product.product_id,
                quantity=quantity,
                order_total=order_total,
                ordered_at=ordered_at,
            )
        )
    return orders


def write_csv(path: Path, headers: Sequence[str], rows: Iterable[Sequence[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def generate_synthetic_data(
    output_dir: Path,
    num_customers: int,
    num_products: int,
    num_orders: int,
    seed_value: int,
) -> None:
    rng = random.Random(seed_value)
    customers = generate_customers(num_customers, rng)
    products = generate_products(num_products, rng)
    orders = generate_orders(num_orders, customers, products, rng)

    write_csv(
        output_dir / "customers.csv",
        ("customer_id", "first_name", "last_name", "email", "status"),
        ((c.customer_id, c.first_name, c.last_name, c.email, c.status) for c in customers),
    )
    write_csv(
        output_dir / "products.csv",
        ("product_id", "name", "category", "unit_price"),
        ((p.product_id, p.name, p.category, f"{p.unit_price:.2f}") for p in products),
    )
    write_csv(
        output_dir / "orders.csv",
        ("order_id", "customer_id", "product_id", "quantity", "order_total", "ordered_at"),
        (
            (
                o.order_id,
                o.customer_id,
                o.product_id,
                o.quantity,
                f"{o.order_total:.2f}",
                o.ordered_at.isoformat(timespec="seconds"),
            )
            for o in orders
        ),
    )


def ingest_to_sqlite(data_dir: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    with connection:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")

        cursor.executescript(
            """
            DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS products;
            DROP TABLE IF EXISTS customers;

            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL CHECK (status IN ('active', 'inactive', 'vip'))
            );

            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                unit_price REAL NOT NULL CHECK (unit_price >= 0)
            );

            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                order_total REAL NOT NULL CHECK (order_total >= 0),
                ordered_at TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            );
            """
        )

        insert_csv(connection, data_dir / "customers.csv", "customers")
        insert_csv(connection, data_dir / "products.csv", "products")
        insert_csv(connection, data_dir / "orders.csv", "orders")


def insert_csv(connection: sqlite3.Connection, csv_path: Path, table_name: str) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"Expected {csv_path} to exist. Generate the data first.")

    with csv_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)
        placeholders = ", ".join("?" for _ in headers)
        connection.executemany(
            f"INSERT INTO {table_name} ({', '.join(headers)}) VALUES ({placeholders})",
            reader,
        )


SQL_QUERIES: dict[str, str] = {
    "top_customers": """
        SELECT c.customer_id, c.first_name || ' ' || c.last_name AS full_name, SUM(o.order_total) AS total_spent
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        GROUP BY c.customer_id
        ORDER BY total_spent DESC
        LIMIT 5;
    """,
    "top_products": """
        SELECT p.product_id, p.name, SUM(o.quantity) AS total_units
        FROM orders o
        JOIN products p ON p.product_id = o.product_id
        GROUP BY p.product_id
        ORDER BY total_units DESC
        LIMIT 5;
    """,
    "monthly_revenue": """
        SELECT substr(ordered_at, 1, 7) AS month, SUM(order_total) AS revenue
        FROM orders
        GROUP BY month
        ORDER BY month DESC;
    """,
}


def run_queries(db_path: Path) -> None:
    if not db_path.exists():
        raise FileNotFoundError(f"SQLite database not found at {db_path}. Ingest data first.")

    connection = sqlite3.connect(db_path)
    with connection:
        for label, statement in SQL_QUERIES.items():
            print(f"\n[{label}]")
            for row in connection.execute(statement):
                print(row)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthetic e-commerce data generator and SQLite loader."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate CSV data files.")
    generate_parser.add_argument("--output-dir", type=Path, default=Path("data"))
    generate_parser.add_argument("--customers", type=int, default=200, help="Number of customers to generate.")
    generate_parser.add_argument("--products", type=int, default=75, help="Number of products to generate.")
    generate_parser.add_argument("--orders", type=int, default=1200, help="Number of orders to generate.")
    generate_parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")

    ingest_parser = subparsers.add_parser("ingest", help="Load CSV files into SQLite.")
    ingest_parser.add_argument("--data-dir", type=Path, default=Path("data"))
    ingest_parser.add_argument("--db-path", type=Path, default=Path("data") / "ecommerce.db")

    query_parser = subparsers.add_parser("query", help="Run predefined SQL queries.")
    query_parser.add_argument("--db-path", type=Path, default=Path("data") / "ecommerce.db")

    pipeline_parser = subparsers.add_parser(
        "pipeline",
        help="Run generate → ingest → query workflow in one step."
    )
    pipeline_parser.add_argument("--data-dir", type=Path, default=Path("data"))
    pipeline_parser.add_argument("--db-path", type=Path, default=Path("data") / "ecommerce.db")
    pipeline_parser.add_argument("--customers", type=int, default=200)
    pipeline_parser.add_argument("--products", type=int, default=75)
    pipeline_parser.add_argument("--orders", type=int, default=1200)
    pipeline_parser.add_argument("--seed", type=int, default=42)

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.command == "generate":
        generate_synthetic_data(args.output_dir, args.customers, args.products, args.orders, args.seed)
        print(f"Data generated under {args.output_dir.resolve()}")
    elif args.command == "ingest":
        ingest_to_sqlite(args.data_dir, args.db_path)
        print(f"SQLite database created at {args.db_path.resolve()}")
    elif args.command == "query":
        run_queries(args.db_path)
    elif args.command == "pipeline":
        generate_synthetic_data(args.data_dir, args.customers, args.products, args.orders, args.seed)
        ingest_to_sqlite(args.data_dir, args.db_path)
        run_queries(args.db_path)
    else:
        raise ValueError(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    main()

