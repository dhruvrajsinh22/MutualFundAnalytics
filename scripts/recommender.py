"""
recommender.py
Day 6 - Task 5: Simple Fund Recommendation System

How it works:
  - investor inputs their risk appetite (Low / Moderate / High)
  - we filter funds by matching risk grade
  - rank by Sharpe ratio (best risk-adjusted return)
  - return top 3 recommendations

Run: python scripts/recommender.py
"""

import os
import sys
import pandas as pd

PROCESSED = "data/processed"


def load_performance():
    """Load scheme performance data, merging in any columns missing from the fund master."""
    perf_path = f"{PROCESSED}/clean_scheme_performance.csv"
    if not os.path.exists(perf_path):
        perf_path = f"{PROCESSED}/sharpe_values.csv"

    perf        = pd.read_csv(perf_path)
    fund_master = pd.read_csv(f"{PROCESSED}/clean_fund_master.csv")

    # clean_scheme_performance.csv uses "risk_grade"; standardise to "risk_category"
    # (the label used everywhere else in this script) if needed.
    if "risk_category" not in perf.columns and "risk_grade" in perf.columns:
        perf = perf.rename(columns={"risk_grade": "risk_category"})

    # only merge columns that are actually missing, so we never clobber
    # existing scheme_name/fund_house columns with duplicate _x/_y suffixes
    wanted_cols = ["scheme_name", "fund_house", "risk_category", "expense_ratio_pct"]
    missing_cols = [c for c in wanted_cols if c not in perf.columns]
    if missing_cols:
        perf = perf.merge(
            fund_master[["amfi_code"] + missing_cols],
            on="amfi_code", how="left"
        )

    return perf


def recommend(risk_appetite, perf):
    """
    Given risk appetite, return top 3 funds by Sharpe ratio.
    risk_appetite: "Low", "Moderate", or "High"
    """
    risk_map = {
        "Low":      ["Low"],
        "Moderate": ["Moderate", "Moderately High"],
        "High":     ["High", "Very High"],
    }

    if risk_appetite not in risk_map:
        print(f"invalid input. choose from: Low, Moderate, High")
        return None

    grades   = risk_map[risk_appetite]
    filtered = perf[perf["risk_category"].isin(grades)].copy()

    if filtered.empty:
        print(f"no funds found for risk appetite: {risk_appetite}")
        return None

    # pick columns to display
    display_cols = ["scheme_name", "fund_house", "sharpe_ratio", "risk_category"]
    if "return_3yr_pct" in filtered.columns:
        display_cols.insert(3, "return_3yr_pct")
    if "expense_ratio_pct" in filtered.columns:
        display_cols.append("expense_ratio_pct")

    top3 = (
        filtered
        .nlargest(3, "sharpe_ratio")[display_cols]
        .reset_index(drop=True)
    )
    top3.index = top3.index + 1
    top3.index.name = "rank"

    return top3


def demo_all_tiers():
    """Print top-3 recommendations for all three risk tiers (Low/Moderate/High). No input required — safe to call from run_pipeline.py."""
    print("=" * 50)
    print("  Bluestock Fund Recommender")
    print("=" * 50)

    perf = load_performance()

    for appetite in ["Low", "Moderate", "High"]:
        print(f"\n  Top 3 funds for {appetite} risk investor:")
        print("  " + "-" * 46)
        result = recommend(appetite, perf)
        if result is not None:
            print(result.to_string())

    return perf


def interactive_mode(perf):
    """Prompt the user for a risk appetite in a loop until they type 'quit'."""
    print("\n" + "=" * 50)
    print("  Enter your risk appetite to get a recommendation")
    print("  Options: Low / Moderate / High  (or 'quit' to exit)")
    print("=" * 50)

    while True:
        user_input = input("\nYour risk appetite: ").strip().title()
        if user_input.lower() in ["quit", "exit", "q"]:
            print("exiting recommender.")
            break
        result = recommend(user_input, perf)
        if result is not None:
            print(f"\nRecommended funds for {user_input} risk profile:")
            print(result.to_string())


def main():
    """Run the printable demo, then drop into interactive mode when attached to a real terminal."""
    perf = demo_all_tiers()
    if sys.stdin.isatty():
        interactive_mode(perf)


if __name__ == "__main__":
    main()
