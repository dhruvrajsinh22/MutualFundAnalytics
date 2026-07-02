import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# Paths
# ============================================================
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# Helper Function
# ============================================================

def save(df, filename):
    output_path = PROCESSED_DIR / filename
    df.to_csv(output_path, index=False)
    print(f"✔ Saved -> {output_path}")


# ============================================================
# 01 FUND MASTER
# ============================================================

print("\nCleaning 01_fund_master.csv...")

fund = pd.read_csv(RAW_DIR / "01_fund_master.csv")

fund["launch_date"] = pd.to_datetime(
    fund["launch_date"],
    errors="coerce"
)

fund = fund.drop_duplicates(subset=["amfi_code"])

fund["expense_ratio_pct"] = pd.to_numeric(
    fund["expense_ratio_pct"],
    errors="coerce"
)

fund["exit_load_pct"] = pd.to_numeric(
    fund["exit_load_pct"],
    errors="coerce"
)

fund = fund.dropna(subset=["amfi_code"])

save(fund, "clean_fund_master.csv")


# ============================================================
# 02 NAV HISTORY
# ============================================================

print("\nCleaning 02_nav_history.csv...")

nav = pd.read_csv(RAW_DIR / "02_nav_history.csv")

nav["date"] = pd.to_datetime(nav["date"])

nav = nav.sort_values(
    ["amfi_code", "date"]
)

nav = nav.drop_duplicates()

nav["nav"] = (
    nav.groupby("amfi_code")["nav"]
    .ffill()
)

nav = nav[
    nav["nav"] > 0
]

save(nav, "clean_nav_history.csv")


# ============================================================
# 03 AUM
# ============================================================

print("\nCleaning 03_aum_by_fund_house.csv...")

aum = pd.read_csv(
    RAW_DIR / "03_aum_by_fund_house.csv"
)

aum["date"] = pd.to_datetime(aum["date"])

aum = aum.drop_duplicates()

aum = aum[
    aum["aum_crore"] > 0
]

aum = aum[
    aum["aum_lakh_crore"] > 0
]

save(
    aum,
    "clean_aum_by_fund_house.csv"
)


# ============================================================
# 04 SIP INFLOWS
# ============================================================

print("\nCleaning 04_monthly_sip_inflows.csv...")

sip = pd.read_csv(
    RAW_DIR / "04_monthly_sip_inflows.csv"
)

sip["month"] = pd.to_datetime(
    sip["month"],
    format="%Y-%m"
)

sip["yoy_growth_pct"] = (
    sip["yoy_growth_pct"]
    .fillna(0)
)

sip = sip.drop_duplicates()

save(
    sip,
    "clean_monthly_sip_inflows.csv"
)


# ============================================================
# 05 CATEGORY INFLOWS
# ============================================================

print("\nCleaning 05_category_inflows.csv...")

cat = pd.read_csv(
    RAW_DIR / "05_category_inflows.csv"
)

cat["month"] = pd.to_datetime(
    cat["month"],
    format="%Y-%m"
)

cat["category"] = (
    cat["category"]
    .str.strip()
)

cat = cat.drop_duplicates()

save(
    cat,
    "clean_category_inflows.csv"
)


# ============================================================
# 06 FOLIO COUNT
# ============================================================

print("\nCleaning 06_industry_folio_count.csv...")

folio = pd.read_csv(
    RAW_DIR / "06_industry_folio_count.csv"
)

folio["month"] = pd.to_datetime(
    folio["month"],
    format="%Y-%m"
)

folio = folio.drop_duplicates()

save(
    folio,
    "clean_industry_folio_count.csv"
)


# ============================================================
# 07 SCHEME PERFORMANCE
# ============================================================

print("\nCleaning 07_scheme_performance.csv...")

perf = pd.read_csv(
    RAW_DIR / "07_scheme_performance.csv"
)

numeric_cols = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct"
]

for col in numeric_cols:
    perf[col] = pd.to_numeric(
        perf[col],
        errors="coerce"
    )

perf["negative_sharpe"] = (
    perf["sharpe_ratio"] < 0
)

perf["expense_ratio_valid"] = (
    perf["expense_ratio_pct"]
    .between(0.1, 2.5)
)

save(
    perf,
    "clean_scheme_performance.csv"
)


# ============================================================
# 08 INVESTOR TRANSACTIONS
# ============================================================

print("\nCleaning 08_investor_transactions.csv...")

txn = pd.read_csv(
    RAW_DIR / "08_investor_transactions.csv"
)

txn["transaction_date"] = pd.to_datetime(
    txn["transaction_date"]
)

txn["transaction_type"] = (
    txn["transaction_type"]
    .str.strip()
    .str.title()
)

mapping = {
    "Sip": "SIP",
    "Lumpsum": "Lumpsum",
    "Redemption": "Redemption"
}

txn["transaction_type"] = (
    txn["transaction_type"]
    .replace(mapping)
)

txn = txn[
    txn["amount_inr"] > 0
]

valid_kyc = [
    "Verified",
    "Pending",
    "Rejected"
]

txn = txn[
    txn["kyc_status"].isin(valid_kyc)
]

save(
    txn,
    "clean_investor_transactions.csv"
)


# ============================================================
# 09 PORTFOLIO HOLDINGS
# ============================================================

print("\nCleaning 09_portfolio_holdings.csv...")

hold = pd.read_csv(
    RAW_DIR / "09_portfolio_holdings.csv"
)

hold["portfolio_date"] = pd.to_datetime(
    hold["portfolio_date"]
)

hold = hold.drop_duplicates()

hold = hold[
    hold["weight_pct"] >= 0
]

save(
    hold,
    "clean_portfolio_holdings.csv"
)


# ============================================================
# 10 BENCHMARK
# ============================================================

print("\nCleaning 10_benchmark_indices.csv...")

bench = pd.read_csv(
    RAW_DIR / "10_benchmark_indices.csv"
)

bench["date"] = pd.to_datetime(
    bench["date"]
)

bench = bench.drop_duplicates()

bench = bench[
    bench["close_value"] > 0
]

save(
    bench,
    "clean_benchmark_indices.csv"
)


# ============================================================
# DONE
# ============================================================

print("\n===================================")
print("ALL 10 DATASETS CLEANED SUCCESSFULLY")
print("Output Folder : data/processed/")
print("===================================")