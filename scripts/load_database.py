"""
load_database.py

Day 2 - Task: Load all cleaned CSVs (data/processed/) into the SQLite
star-schema warehouse (database/bluestock_mf.db), then verify row counts
match between source CSV and destination table.

Run from project root: python scripts/load_database.py
"""

import sqlite3
import os
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
DATA_PATH = BASE_DIR / "data" / "processed"

# Maps each cleaned CSV to its destination table in schema.sql
TABLE_MAP = {
    "clean_fund_master.csv": "dim_fund",
    "clean_nav_history.csv": "fact_nav",
    "clean_aum_by_fund_house.csv": "fact_aum",
    "clean_monthly_sip_inflows.csv": "fact_sip",
    "clean_category_inflows.csv": "fact_category_inflows",
    "clean_industry_folio_count.csv": "fact_folio",
    "clean_scheme_performance.csv": "fact_performance",
    "clean_investor_transactions.csv": "fact_transactions",
    "clean_portfolio_holdings.csv": "fact_holdings",
    "clean_benchmark_indices.csv": "fact_benchmark",
}

# Auto-increment primary keys that don't exist in the source CSVs
AUTO_ID_COLUMNS = [
    "nav_id", "performance_id", "transaction_id", "aum_id", "sip_id",
    "inflow_id", "folio_id", "holding_id", "benchmark_id",
]


def reset_database():
    """Delete any existing database file and open a fresh connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        os.remove(DB_PATH)
        print("Old database removed.")
    return sqlite3.connect(DB_PATH)


def create_schema(conn):
    """Execute sql/schema.sql against the given connection."""
    print("\nCreating database schema...")
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    print("Tables created successfully.")


def populate_dim_date(conn, start="2020-01-01", end="2027-12-31"):
    """
    Generate one row per calendar date between `start` and `end` (inclusive)
    into dim_date. Covers every date used across NAV, AUM, SIP, transaction,
    and benchmark data with margin for future refreshes.
    """
    dates = pd.date_range(start=start, end=end, freq="D")
    dim_date = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "year": dates.year,
        "month": dates.month,
        "quarter": dates.quarter,
        "month_name": dates.strftime("%B"),
        "day_of_week": dates.strftime("%A"),
        "is_weekday": (dates.dayofweek < 5).astype(int),
    })
    dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
    print(f"Populated dim_date -> {len(dim_date)} rows ({start} to {end})")


def load_table(conn, csv_file, table_name):
    """Load one cleaned CSV into its destination table."""
    df = pd.read_csv(DATA_PATH / csv_file)

    # fact_nav's date column is named nav_date in the schema
    if table_name == "fact_nav":
        df = df.rename(columns={"date": "nav_date"})

    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    table_columns = [row[1] for row in cursor.fetchall() if row[1] not in AUTO_ID_COLUMNS]

    df = df[[c for c in df.columns if c in table_columns]]
    df.to_sql(table_name, conn, if_exists="append", index=False)
    print(f"Loaded {csv_file} -> {table_name} ({len(df)} rows)")


def verify_row_counts(conn):
    """Print a PASS/FAIL comparison of CSV rows vs. loaded DB rows per table."""
    print("\nRow Count Verification")
    print("-" * 60)
    cursor = conn.cursor()
    for csv_file, table_name in TABLE_MAP.items():
        csv_rows = len(pd.read_csv(DATA_PATH / csv_file))
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        db_rows = cursor.fetchone()[0]
        status = "PASS" if csv_rows == db_rows else "FAIL"
        print(f"{table_name:<30} CSV={csv_rows:<8} DB={db_rows:<8} {status}")


def main():
    print("=" * 60)
    print("Bluestock Mutual Fund Analytics — Loading SQLite Database")
    print("=" * 60)

    conn = reset_database()
    create_schema(conn)
    populate_dim_date(conn)

    print("\nLoading data...")
    for csv_file, table_name in TABLE_MAP.items():
        load_table(conn, csv_file, table_name)

    verify_row_counts(conn)

    conn.commit()
    conn.close()

    print("\n" + "=" * 60)
    print("Database created successfully!")
    print(f"Database Location : {DB_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    main()
