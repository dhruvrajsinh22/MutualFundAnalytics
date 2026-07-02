import pandas as pd
from pathlib import Path

RAW_FOLDER = Path("data/raw")

csv_files = sorted(RAW_FOLDER.glob("*.csv"))

for file in csv_files:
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

    print("\n")