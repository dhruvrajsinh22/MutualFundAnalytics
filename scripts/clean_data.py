"""
clean_data.py

Day 1-2 - Task: Clean all 10 raw datasets and write analysis-ready CSVs.

Each `clean_*` function loads one raw source file, standardises its dtypes
(dates, numerics), drops invalid/duplicate rows, and writes the result to
data/processed/. Run standalone or import `clean_all()` from run_pipeline.py.

Run from project root: python scripts/clean_data.py
"""

import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def save(df, filename):
    """Write `df` to data/processed/`filename` and log the output path."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = PROCESSED_DIR / filename
    df.to_csv(output_path, index=False)
    print(f"Saved -> {output_path}")
    return output_path


def clean_fund_master():
    """Clean 01_fund_master.csv: parse launch dates, dedupe, coerce numerics."""
    print("\nCleaning 01_fund_master.csv...")
    fund = pd.read_csv(RAW_DIR / "01_fund_master.csv")

    fund["launch_date"] = pd.to_datetime(fund["launch_date"], errors="coerce")
    fund = fund.drop_duplicates(subset=["amfi_code"])
    fund["expense_ratio_pct"] = pd.to_numeric(fund["expense_ratio_pct"], errors="coerce")
    fund["exit_load_pct"] = pd.to_numeric(fund["exit_load_pct"], errors="coerce")
    fund = fund.dropna(subset=["amfi_code"])

    return save(fund, "clean_fund_master.csv")


def clean_nav_history():
    """Clean 02_nav_history.csv: sort, dedupe, forward-fill gaps, drop non-positive NAVs."""
    print("\nCleaning 02_nav_history.csv...")
    nav = pd.read_csv(RAW_DIR / "02_nav_history.csv")

    nav["date"] = pd.to_datetime(nav["date"])
    nav = nav.sort_values(["amfi_code", "date"]).drop_duplicates()
    nav["nav"] = nav.groupby("amfi_code")["nav"].ffill()
    nav = nav[nav["nav"] > 0]

    return save(nav, "clean_nav_history.csv")


def clean_aum_by_fund_house():
    """Clean 03_aum_by_fund_house.csv: dedupe and drop non-positive AUM rows."""
    print("\nCleaning 03_aum_by_fund_house.csv...")
    aum = pd.read_csv(RAW_DIR / "03_aum_by_fund_house.csv")

    aum["date"] = pd.to_datetime(aum["date"])
    aum = aum.drop_duplicates()
    aum = aum[(aum["aum_crore"] > 0) & (aum["aum_lakh_crore"] > 0)]

    return save(aum, "clean_aum_by_fund_house.csv")


def clean_monthly_sip_inflows():
    """Clean 04_monthly_sip_inflows.csv: parse month, fill missing YoY growth."""
    print("\nCleaning 04_monthly_sip_inflows.csv...")
    sip = pd.read_csv(RAW_DIR / "04_monthly_sip_inflows.csv")

    sip["month"] = pd.to_datetime(sip["month"], format="%Y-%m")
    sip["yoy_growth_pct"] = sip["yoy_growth_pct"].fillna(0)
    sip = sip.drop_duplicates()

    return save(sip, "clean_monthly_sip_inflows.csv")


def clean_category_inflows():
    """Clean 05_category_inflows.csv: parse month, strip category whitespace."""
    print("\nCleaning 05_category_inflows.csv...")
    cat = pd.read_csv(RAW_DIR / "05_category_inflows.csv")

    cat["month"] = pd.to_datetime(cat["month"], format="%Y-%m")
    cat["category"] = cat["category"].str.strip()
    cat = cat.drop_duplicates()

    return save(cat, "clean_category_inflows.csv")


def clean_industry_folio_count():
    """Clean 06_industry_folio_count.csv: parse month, dedupe."""
    print("\nCleaning 06_industry_folio_count.csv...")
    folio = pd.read_csv(RAW_DIR / "06_industry_folio_count.csv")

    folio["month"] = pd.to_datetime(folio["month"], format="%Y-%m")
    folio = folio.drop_duplicates()

    return save(folio, "clean_industry_folio_count.csv")


def clean_scheme_performance():
    """Clean 07_scheme_performance.csv: coerce numeric metrics, flag anomalies."""
    print("\nCleaning 07_scheme_performance.csv...")
    perf = pd.read_csv(RAW_DIR / "07_scheme_performance.csv")

    numeric_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct",
    ]
    for col in numeric_cols:
        perf[col] = pd.to_numeric(perf[col], errors="coerce")

    perf["negative_sharpe"] = perf["sharpe_ratio"] < 0
    perf["expense_ratio_valid"] = perf["expense_ratio_pct"].between(0.1, 2.5)

    return save(perf, "clean_scheme_performance.csv")


def clean_investor_transactions():
    """Clean 08_investor_transactions.csv: normalise transaction types, filter invalid rows."""
    print("\nCleaning 08_investor_transactions.csv...")
    txn = pd.read_csv(RAW_DIR / "08_investor_transactions.csv")

    txn["transaction_date"] = pd.to_datetime(txn["transaction_date"])
    txn["transaction_type"] = txn["transaction_type"].str.strip().str.title()

    mapping = {"Sip": "SIP", "Lumpsum": "Lumpsum", "Redemption": "Redemption"}
    txn["transaction_type"] = txn["transaction_type"].replace(mapping)

    txn = txn[txn["amount_inr"] > 0]

    valid_kyc = ["Verified", "Pending", "Rejected"]
    txn = txn[txn["kyc_status"].isin(valid_kyc)]

    return save(txn, "clean_investor_transactions.csv")


def clean_portfolio_holdings():
    """Clean 09_portfolio_holdings.csv: dedupe, drop negative weights."""
    print("\nCleaning 09_portfolio_holdings.csv...")
    hold = pd.read_csv(RAW_DIR / "09_portfolio_holdings.csv")

    hold["portfolio_date"] = pd.to_datetime(hold["portfolio_date"])
    hold = hold.drop_duplicates()
    hold = hold[hold["weight_pct"] >= 0]

    return save(hold, "clean_portfolio_holdings.csv")


def clean_benchmark_indices():
    """Clean 10_benchmark_indices.csv: dedupe, drop non-positive index levels."""
    print("\nCleaning 10_benchmark_indices.csv...")
    bench = pd.read_csv(RAW_DIR / "10_benchmark_indices.csv")

    bench["date"] = pd.to_datetime(bench["date"])
    bench = bench.drop_duplicates()
    bench = bench[bench["close_value"] > 0]

    return save(bench, "clean_benchmark_indices.csv")


def clean_all():
    """Run every cleaning function in source order. Used by run_pipeline.py."""
    clean_fund_master()
    clean_nav_history()
    clean_aum_by_fund_house()
    clean_monthly_sip_inflows()
    clean_category_inflows()
    clean_industry_folio_count()
    clean_scheme_performance()
    clean_investor_transactions()
    clean_portfolio_holdings()
    clean_benchmark_indices()


def main():
    clean_all()
    print("\n===================================")
    print("ALL 10 DATASETS CLEANED SUCCESSFULLY")
    print(f"Output Folder : {PROCESSED_DIR}/")
    print("===================================")


if __name__ == "__main__":
    main()
