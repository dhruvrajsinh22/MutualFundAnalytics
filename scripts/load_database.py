import sqlite3
import os   
import pandas as pd
from pathlib import Path

# ==========================================================
# PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "bluestock_mf.db"

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print("Old database removed.")
    conn = sqlite3.connect(DB_PATH)
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
DATA_PATH = BASE_DIR / "data" / "processed"

# ==========================================================
# CONNECT DATABASE
# ==========================================================

print("=" * 60)
print("Bluestock Mutual Fund Analytics")
print("Loading SQLite Database...")
print("=" * 60)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ==========================================================
# CREATE TABLES FROM SCHEMA
# ==========================================================

print("\nCreating database schema...")

with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    schema = f.read()

cursor.executescript(schema)

print("✓ Tables created successfully.")

# ==========================================================
# CSV -> TABLE MAPPING
# ==========================================================

tables = {
    "clean_fund_master.csv": "dim_fund",
    "clean_nav_history.csv": "fact_nav",
    "clean_aum_by_fund_house.csv": "fact_aum",
    "clean_monthly_sip_inflows.csv": "fact_sip",
    "clean_category_inflows.csv": "fact_category_inflows",
    "clean_industry_folio_count.csv": "fact_folio",
    "clean_scheme_performance.csv": "fact_performance",
    "clean_investor_transactions.csv": "fact_transactions",
    "clean_portfolio_holdings.csv": "fact_holdings",
    "clean_benchmark_indices.csv": "fact_benchmark"
}

print("\nLoading data...\n")

# ==========================================================
# LOAD CSV FILES
# ==========================================================

for csv_file, table_name in tables.items():

    file_path = DATA_PATH / csv_file

    print(f"\nLoading {csv_file} -> {table_name}")

    df = pd.read_csv(file_path)

    # Rename columns to match schema
    if table_name == "fact_nav":
        df.rename(columns={"date": "nav_date"}, inplace=True)

    # Read table columns from SQLite
    cursor.execute(f"PRAGMA table_info({table_name})")

    table_columns = [row[1] for row in cursor.fetchall()]

    # Remove auto-increment primary keys
    auto_ids = [
        "nav_id",
        "performance_id",
        "transaction_id",
        "aum_id",
        "sip_id",
        "inflow_id",
        "folio_id",
        "holding_id",
        "benchmark_id"
    ]

    table_columns = [c for c in table_columns if c not in auto_ids]

    # Keep only columns that exist in the table
    df = df[[c for c in df.columns if c in table_columns]]

    # Load data
    df.to_sql(
        table_name,
        conn,
        if_exists="append",
        index=False
    )

    print(f"✓ {len(df)} rows inserted.")



# ==========================================================
# VERIFY ROW COUNTS
# ==========================================================

print("\nRow Count Verification")
print("-" * 60)

for csv_file, table_name in tables.items():

    csv_rows = len(pd.read_csv(DATA_PATH / csv_file))

    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")

    db_rows = cursor.fetchone()[0]

    status = "PASS" if csv_rows == db_rows else "FAIL"

    print(f"{table_name:<30} CSV={csv_rows:<8} DB={db_rows:<8} {status}")

# ==========================================================
# SHOW TABLES
# ==========================================================

print("\nDatabase Tables")
print("-" * 60)

cursor.execute("""
SELECT name
FROM sqlite_master
WHERE type='table'
ORDER BY name;
""")

for table in cursor.fetchall():
    print(table[0])

# ==========================================================
# FINISH
# ==========================================================

conn.commit()
conn.close()

print("\n" + "=" * 60)
print("Database created successfully!")
print(f"Database Location : {DB_PATH}")
print("=" * 60)