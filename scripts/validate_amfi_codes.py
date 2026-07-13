"""
validate_amfi_codes.py

Day 1 - Data quality check: confirm every AMFI code in the fund master
also has NAV history, so downstream joins (performance/risk analytics)
don't silently drop funds.

Run from project root: python scripts/validate_amfi_codes.py
"""

import pandas as pd

FUND_MASTER_PATH = "data/raw/01_fund_master.csv"
NAV_HISTORY_PATH = "data/raw/02_nav_history.csv"


def find_missing_codes(fund_master_path=FUND_MASTER_PATH, nav_history_path=NAV_HISTORY_PATH):
    """Return the set of AMFI codes present in fund_master but absent from nav_history."""
    fund_master = pd.read_csv(fund_master_path)
    nav_history = pd.read_csv(nav_history_path)

    master_codes = set(fund_master["amfi_code"])
    nav_codes = set(nav_history["amfi_code"])

    return master_codes - nav_codes


def main():
    missing = find_missing_codes()

    print("Missing Codes")
    for code in missing:
        print(code)

    print("Total Missing:", len(missing))


if __name__ == "__main__":
    main()
