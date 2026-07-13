"""
data_ingestion.py

Day 1 - Task 3: Load and inspect all raw mutual fund datasets.

Scans data/raw/ for every CSV file and prints a concise shape + null-count
summary for each one, so we can spot obvious data-quality issues (wrong
dtypes, missing values, empty files) before writing any cleaning logic.

Run from project root: python scripts/data_ingestion.py
"""

import os
import pandas as pd

RAW_DATA_DIR = "data/raw"


def list_csv_files(folder):
    """Return the names of every .csv file in `folder`."""
    return [f for f in os.listdir(folder) if f.endswith(".csv")]


def inspect_dataframe(filepath):
    """
    Load a CSV and print a one-line shape/null summary.

    Returns the loaded DataFrame so callers can inspect it further if needed.
    """
    df = pd.read_csv(filepath)
    null_cols = df.columns[df.isnull().any()].tolist()
    print(f"{os.path.basename(filepath):<35} shape={df.shape}  "
          f"columns_with_nulls={null_cols or 'none'}")
    return df


def main():
    csv_files = sorted(list_csv_files(RAW_DATA_DIR))
    print(f"Found {len(csv_files)} raw CSV files in {RAW_DATA_DIR}/\n")
    for file in csv_files:
        full_path = os.path.join(RAW_DATA_DIR, file)
        inspect_dataframe(full_path)


if __name__ == "__main__":
    main()
