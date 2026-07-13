"""
explore_fund_master.py

Day 1 - Dev utility: print the distinct values in the fund master's
categorical columns (fund_house, category, sub_category, risk_category).

Used during early data exploration to sanity-check what values actually
appear in the raw file before writing cleaning/validation logic. Not part
of the automated pipeline (run_pipeline.py) — run manually when needed.

Run from project root: python scripts/explore_fund_master.py
"""

import pandas as pd

FUND_MASTER_PATH = "data/raw/01_fund_master.csv"


def main():
    df = pd.read_csv(FUND_MASTER_PATH)

    print("Fund Houses")
    print(df["fund_house"].unique())

    print("\nCategories")
    print(df["category"].unique())

    print("\nSub Categories")
    print(df["sub_category"].unique())

    print("\nRisk category")
    print(df["risk_category"].unique())


if __name__ == "__main__":
    main()
