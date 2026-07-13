"""
test_queries.py

Day 2 - Dev utility: run a couple of sanity-check SQL queries against the
warehouse to confirm joins and aggregations behave as expected after a
load. Not part of the automated pipeline (run_pipeline.py) — run manually
after load_database.py when you want a quick spot-check.

Run from project root: python scripts/test_queries.py
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("database/bluestock_mf.db")

QUERIES = [
    """
    SELECT d.scheme_name, d.fund_house, p.aum_crore
    FROM fact_performance p
    JOIN dim_fund d ON p.amfi_code = d.amfi_code
    ORDER BY p.aum_crore DESC
    LIMIT 5
    """,
    """
    SELECT strftime('%Y-%m', nav_date), AVG(nav)
    FROM fact_nav
    GROUP BY strftime('%Y-%m', nav_date)
    """,
]


def run_queries(queries=QUERIES, preview_rows=5):
    """Execute each query in `queries` and print up to `preview_rows` results."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for i, query in enumerate(queries, start=1):
        print("=" * 60)
        print(f"Query {i}")
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows[:preview_rows]:
            print(row)

    conn.close()


if __name__ == "__main__":
    run_queries()
