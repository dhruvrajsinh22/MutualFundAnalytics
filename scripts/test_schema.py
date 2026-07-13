"""
test_schema.py

Day 2 - Dev utility: create (or verify) the SQLite schema on its own,
without loading any data. Useful for quickly checking sql/schema.sql is
valid and lists every table it should. load_database.py does this same
step automatically as part of the full load, so this script is mainly
for standalone schema debugging.

Run from project root: python scripts/test_schema.py
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("database/bluestock_mf.db")
SCHEMA_PATH = Path("sql/schema.sql")


def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    cursor.executescript(schema)
    print("Schema created successfully.")

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print("\nTables:")
    for table in tables:
        print("-", table[0])

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
