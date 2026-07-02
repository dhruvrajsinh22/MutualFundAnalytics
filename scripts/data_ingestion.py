"""
data_ingestion.py
Day 1 - Task 3: Load and inspect all 10 raw mutual fund datasets.
"""

import os
import pandas as pd

RAW_DATA_DIR = "data/raw"


def list_csv_files(folder):
    all_files = os.listdir(folder)
    csv_files = [f for f in all_files if f.endswith(".csv")]
    return csv_files


def inspect_dataframe(filepath):
    df = pd.read_csv(filepath)
    print(f"\n--- {filepath} ---")
    print("Shape:", df.shape)
    print("\nDtypes:\n", df.dtypes)
    print("\nHead:\n", df.head())
    print("\nNulls:\n", df.isnull().sum())
    return df


def main():
    csv_files = list_csv_files(RAW_DATA_DIR)
    for file in csv_files:
        full_path = os.path.join(RAW_DATA_DIR, file)
        inspect_dataframe(full_path)


if __name__ == "__main__":
    main()