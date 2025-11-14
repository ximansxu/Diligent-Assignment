# Synthetic E-commerce Data Pipeline

A single script that creates synthetic customers, products, and orders, persists them as CSV files, loads them into SQLite, and runs opinionated analytics so you can demonstrate end-to-end data workflows without wrangling messy inputs.

## Why This Exists

- **Deterministic demos**: tune the random seed to regenerate identical datasets for docs, talks, or automated tests.
- **Low-effort onboarding**: one file (`main.py`) exposes all functionality, so newcomers can trace data flow quickly.
- **Composable workflows**: run generation, ingestion, and querying separately or as a chained pipeline.

## Project Layout

```
├── data/               # Generated CSV files and SQLite database (gitignored)
├── scripts/            # Optional playground for notebooks/dashboards
├── main.py             # CLI entry point for every workflow
├── requirements.txt    # Third-party dependencies (currently empty)
└── README.md
```

## Setup

1. Install Python 3.11+.
2. (Recommended) create a virtualenv:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate # macOS/Linux
   ```
3. Install dependencies (placeholder today but future-proof):
   ```bash
   pip install -r requirements.txt
   ```

## CLI Cheatsheet

| Command | Purpose | Common flags |
|---------|---------|--------------|
| `python main.py generate` | Write CSVs to `data/` | `--customers`, `--products`, `--orders`, `--seed`, `--output-dir` |
| `python main.py ingest` | Load CSVs into SQLite | `--data-dir`, `--db-path` |
| `python main.py query` | Run canned SQL queries | `--db-path` |
| `python main.py pipeline` | Run generate → ingest → query | Same flags as `generate` plus storage overrides |

### End-to-end example

```bash
python main.py pipeline --customers 500 --products 150 --orders 5000 --seed 2025 --data-dir data --db-path data/ecommerce.db
```

## Data Model

| Table | Key fields | Notes |
|-------|------------|-------|
| `customers` | `customer_id`, `email`, `status` | Status is validated (`active`, `inactive`, `vip`). |
| `products` | `product_id`, `category`, `unit_price` | Prices are positive floats with lightweight variability per category. |
| `orders` | `order_id`, foreign keys to customers/products | Includes quantity, order_total, ISO timestamp. |

Generated CSV headers map 1:1 to table columns, enabling seamless re-use in other databases or BI tools.

## Built-in Analytics

The `query` command currently surfaces three ready-to-demo questions (see `SQL_QUERIES` inside `main.py`):

- `top_customers` – highest total spend.
- `top_products` – most units sold.
- `monthly_revenue` – revenue aggregated by month (UTC).

Extend the list by adding SQL snippets to the dictionary; each entry prints with its label for easy terminal parsing.

## Customization Tips

- Point `--data-dir` and `--db-path` at temporary folders when benchmarking another warehouse (DuckDB, Postgres, etc.).
- Use the deterministic seed to snapshot a dataset, commit it, and run regression tests on data quality rules.
- Drop notebooks or dashboards into `scripts/` for richer storytelling without bloating the core repo.

## Next Ideas

- Ship sample notebooks that join the SQLite database with pandas or DuckDB.
- Add GitHub Actions to regenerate sample data and attach it as an artifact.
- Publish a container image that wraps the CLI for zero-dependency demos.

