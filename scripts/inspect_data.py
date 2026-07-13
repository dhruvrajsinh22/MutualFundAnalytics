"""
inspect_data.py

Day 1 - Dev utility: print a full profile (shape, columns, dtypes, nulls,
duplicates, head) for every raw CSV in data/raw/.

This is a deeper, file-by-file version of data_ingestion.py's summary —
useful when digging into a specific data-quality issue. Not part of the
automated pipeline (run_pipeline.py) — run manually when needed.

Run from project root: python scripts/inspect_data.py
"""

import pandas as pd
from pathlib import Path

RAW_FOLDER = Path("data/raw")


def profile_file(file):
    """Print a full profile for a single CSV file."""
    print("=" * 80)
    print(f"FILE: {file.name}")

    df = pd.read_csv(file)

    print(f"\nShape: {df.shape}")
    print("\nColumns:")
    print(df.columns.tolist())
    print("\nData Types:")
    print(df.dtypes)
    print("\nMissing Values:")
    print(df.isnull().sum())
    print("\nDuplicate Rows:")
    print(df.duplicated().sum())
    print("\nFirst 5 Rows:")
    print(df.head())
    print()


def main():
    csv_files = sorted(RAW_FOLDER.glob("*.csv"))
    for file in csv_files:
        profile_file(file)


if __name__ == "__main__":
    main()
