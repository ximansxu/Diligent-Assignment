# Synthetic E-commerce Data Pipeline

Generate clean, reproducible synthetic datasets for a small e-commerce environment, load them into SQLite, and explore pre-defined analytical queries—all with a single, minimal codebase.

## Project Structure

```
├── data/               # Generated CSV files and SQLite database
├── scripts/            # Reserved for auxiliary utilities (optional)
├── main.py             # CLI entry point for the entire workflow
├── requirements.txt    # Third-party dependency list (empty for now)
└── README.md
```

## Prerequisites

- Python 3.11 or newer
- Optional: a virtual environment (`python -m venv .venv`)

Install requirements (none yet, but keeps the workflow consistent):

```bash
pip install -r requirements.txt
```

## Quick Start

1. **Generate CSV datasets**
   ```bash
   python main.py generate
   ```
   Outputs `customers.csv`, `products.csv`, and `orders.csv` to `data/`.

2. **Ingest into SQLite**
   ```bash
   python main.py ingest
   ```
   Creates/overwrites `data/ecommerce.db` with the generated tables.

3. **Run analytic queries**
   ```bash
   python main.py query
   ```
   Prints the results of curated SQL queries (top customers, top products, monthly revenue).

Prefer a single command? Execute the end-to-end pipeline:

```bash
python main.py pipeline
```

## Configuration

- Adjust dataset sizes (customers, products, orders) or the random seed directly from the CLI:
  ```bash
  python main.py generate --customers 500 --products 150 --orders 5000 --seed 2025
  ```
- Use `--data-dir` to route output files elsewhere and `--db-path` for custom database locations when ingesting or querying.

## SQL Coverage

The built-in queries (see `main.py`) answer common business questions:

- `top_customers` — highest total spend across all orders.
- `top_products` — best-selling products by units sold.
- `monthly_revenue` — revenue trend aggregated per calendar month.

Extend or replace these queries by editing the `SQL_QUERIES` dictionary.

## Next Steps

- Add notebooks or dashboards under `scripts/` for further analysis.
- Swap SQLite for another warehouse (e.g., DuckDB, PostgreSQL) with minimal changes.
- Integrate with orchestration tooling (GitHub Actions, Airflow) for automated refreshes.

