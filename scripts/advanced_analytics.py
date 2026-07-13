"""
advanced_analytics.py
Day 6 - Advanced Analytics + Risk Metrics

Run from project root: python scripts/advanced_analytics.py
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

PROCESSED  = "data/processed"
CHARTS     = "charts"
os.makedirs(PROCESSED, exist_ok=True)
os.makedirs(CHARTS, exist_ok=True)

RF_DAILY = 0.065 / 252


def load_data():
    """
    Load NAV, transactions, fund master, and holdings for advanced analytics.

    Tries a few candidate filenames per dataset (in case an earlier script
    saved under a slightly different name) and computes daily_return if it
    isn't already present in the NAV file.
    """
    print("loading data...")

    nav_files = ["clean_nav_history.csv", "clean_nav.csv", "returns_computed.csv"]
    nav = None
    for f in nav_files:
        path = f"{PROCESSED}/{f}"
        if os.path.exists(path):
            nav = pd.read_csv(path)
            print(f"  loaded nav from {f}")
            break

    if nav is None:
        raise FileNotFoundError("could not find nav file in data/processed/")

    if "nav_date" in nav.columns:
        nav = nav.rename(columns={"nav_date": "date"})
    nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
    nav = nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)

    if "daily_return" not in nav.columns:
        nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()

    txn_files = ["clean_investor_transactions.csv", "clean_transactions.csv"]
    txn = None
    for f in txn_files:
        path = f"{PROCESSED}/{f}"
        if os.path.exists(path):
            txn = pd.read_csv(path)
            print(f"  loaded transactions from {f}")
            break

    fund_master = pd.read_csv(f"{PROCESSED}/clean_fund_master.csv")
    print(f"  loaded fund master")

    holdings_path = f"{PROCESSED}/clean_portfolio_holdings.csv"
    holdings = pd.read_csv(holdings_path) if os.path.exists(holdings_path) else None
    if holdings is not None:
        print(f"  loaded portfolio holdings")

    return nav, txn, fund_master, holdings


# ── TASK 1: VaR and CVaR ──────────────────────────────────────────────────
# VaR = on a bad day (worst 5%), how much could I lose?
# CVaR = if it IS a bad day, what is the average loss?
def compute_var_cvar(nav, fund_master):
    """
    Compute Historical VaR and CVaR (95% and 99%) per fund.

    VaR_95 = 5th percentile of the daily return distribution (worst 5% of
    days). CVaR_95 = mean of returns at or below that threshold, capturing
    how bad the tail actually gets beyond VaR. Funds with fewer than 50
    return observations are skipped. Writes var_cvar_report.csv.
    """
    print("\n--- Task 1: VaR and CVaR ---")

    results = []

    for code, group in nav.groupby("amfi_code"):
        r = group["daily_return"].dropna()

        if len(r) < 50:
            continue

        var_95  = np.percentile(r, 5)
        cvar_95 = r[r <= var_95].mean()
        var_99  = np.percentile(r, 1)
        cvar_99 = r[r <= var_99].mean()

        results.append({
            "amfi_code":   code,
            "var_95":      round(var_95, 6),
            "cvar_95":     round(cvar_95, 6),
            "var_99":      round(var_99, 6),
            "cvar_99":     round(cvar_99, 6),
            "var_95_pct":  f"{var_95*100:.2f}%",
            "cvar_95_pct": f"{cvar_95*100:.2f}%",
        })

    var_df = pd.DataFrame(results)
    var_df = var_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category"]],
        on="amfi_code", how="left"
    )
    var_df = var_df.sort_values("var_95")

    out = f"{PROCESSED}/var_cvar_report.csv"
    var_df.to_csv(out, index=False)
    print(var_df[["scheme_name", "var_95_pct", "cvar_95_pct"]].head(5).to_string(index=False))
    print(f"... saved {len(var_df)} funds -> {out}")
    return var_df


# ── TASK 2: Rolling 90-day Sharpe ─────────────────────────────────────────
# instead of one Sharpe for all time, we slide a 90-day window
# to see if the fund is getting better or worse over time
def rolling_sharpe_chart(nav, fund_master):
    """
    Plot a 90-day rolling annualised Sharpe ratio for the 5 funds with the
    most NAV history, to show how risk-adjusted performance evolves over
    time rather than relying on one static, full-period Sharpe figure.
    Saves charts/rolling_sharpe_chart.png.
    """
    print("\n--- Task 2: Rolling Sharpe Chart ---")

    top5_codes = (
        nav.groupby("amfi_code")["daily_return"]
        .count()
        .nlargest(5)
        .index.tolist()
    )

    fig, ax = plt.subplots(figsize=(13, 6))
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]

    for code, color in zip(top5_codes, colors):
        group = nav[nav["amfi_code"] == code].sort_values("date")
        r = group.set_index("date")["daily_return"].dropna()

        rolling_mean   = r.rolling(90).mean()
        rolling_std    = r.rolling(90).std()
        rolling_sharpe = ((rolling_mean - RF_DAILY) / rolling_std) * np.sqrt(252)

        name  = fund_master[fund_master["amfi_code"] == code]["scheme_name"].values
        label = name[0][:30] if len(name) > 0 else str(code)

        ax.plot(rolling_sharpe.index, rolling_sharpe.values,
                label=label, color=color, linewidth=1.5, alpha=0.85)

    ax.axhline(y=1, color="green", linestyle="--", alpha=0.5, linewidth=1, label="Sharpe = 1 (good)")
    ax.axhline(y=0, color="red",   linestyle="--", alpha=0.5, linewidth=1, label="Sharpe = 0")
    ax.set_title("Rolling 90-Day Sharpe Ratio — Top 5 Funds", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Sharpe Ratio (Annualised)")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.25)
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=25)
    plt.tight_layout()

    out = f"{CHARTS}/rolling_sharpe_chart.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"chart saved -> {out}")


# ── TASK 3: Investor Cohort Analysis ──────────────────────────────────────
# cohort = group of investors who made their first investment in same year
# helps understand if newer investors invest more or less than older ones
def cohort_analysis(txn, fund_master):
    """
    Group investors by the calendar year of their first transaction and
    compare investment behaviour (avg SIP amount, total invested, top fund
    preference) across acquisition cohorts. Writes cohort_analysis.csv.
    """
    print("\n--- Task 3: Investor Cohort Analysis ---")

    if txn is None:
        print("  no transaction data, skipping")
        return None

    txn = txn.copy()
    txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")

    first_txn = (
        txn.groupby("investor_id")["transaction_date"]
        .min().reset_index()
        .rename(columns={"transaction_date": "first_txn_date"})
    )
    first_txn["cohort_year"] = first_txn["first_txn_date"].dt.year

    txn = txn.merge(first_txn[["investor_id", "cohort_year"]], on="investor_id", how="left")

    cohort_summary = txn.groupby("cohort_year").agg(
        num_investors    = ("investor_id", "nunique"),
        total_invested   = ("amount_inr", "sum"),
        avg_sip_amount   = ("amount_inr", "mean"),
        num_transactions = ("investor_id", "count"),
    ).reset_index()

    cohort_summary["avg_invested_per_investor"] = (
        cohort_summary["total_invested"] / cohort_summary["num_investors"]
    ).round(0)
    cohort_summary["avg_sip_amount"] = cohort_summary["avg_sip_amount"].round(0)

    fund_pref = (
        txn.groupby(["cohort_year", "amfi_code"]).size()
        .reset_index(name="txn_count")
        .sort_values(["cohort_year", "txn_count"], ascending=[True, False])
        .groupby("cohort_year").first().reset_index()
        .merge(fund_master[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
        [["cohort_year", "scheme_name"]]
        .rename(columns={"scheme_name": "top_fund_preference"})
    )

    cohort_summary = cohort_summary.merge(fund_pref, on="cohort_year", how="left")

    out = f"{PROCESSED}/cohort_analysis.csv"
    cohort_summary.to_csv(out, index=False)
    print(cohort_summary.to_string(index=False))
    print(f"saved -> {out}")
    return cohort_summary


# ── TASK 4: SIP Continuation Analysis ────────────────────────────────────
# find investors who skip months (gap > 35 days between SIPs)
# these are at-risk of cancelling their SIP
def sip_continuity(txn):
    """
    Flag SIP investors as 'at-risk' of lapsing based on contribution cadence.

    Restricted to investors with 6+ SIP transactions (enough history to
    judge a pattern). Computes the average gap between consecutive SIPs;
    an average gap beyond 35 days (vs. a healthy ~30-day monthly cadence)
    is flagged 'at-risk'. Writes sip_continuity.csv.
    """
    print("\n--- Task 4: SIP Continuation Analysis ---")

    if txn is None:
        print("  no transaction data, skipping")
        return None

    txn = txn.copy()
    txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")

    sip = txn[txn["transaction_type"].str.upper() == "SIP"].copy()
    sip = sip.sort_values(["investor_id", "transaction_date"])

    sip["prev_date"] = sip.groupby("investor_id")["transaction_date"].shift(1)
    sip["gap_days"]  = (sip["transaction_date"] - sip["prev_date"]).dt.days

    # only investors with 6+ SIPs
    sip_counts = sip.groupby("investor_id").size()
    active     = sip_counts[sip_counts >= 6].index
    sip        = sip[sip["investor_id"].isin(active)]

    summary = sip.groupby("investor_id").agg(
        num_sips      = ("transaction_date", "count"),
        avg_gap_days  = ("gap_days", "mean"),
        max_gap_days  = ("gap_days", "max"),
        total_sip_amt = ("amount_inr", "sum"),
    ).reset_index()

    summary["avg_gap_days"] = summary["avg_gap_days"].round(1)
    summary["status"] = summary["avg_gap_days"].apply(
        lambda x: "at-risk" if x > 35 else "regular"
    )

    at_risk = (summary["status"] == "at-risk").sum()
    total   = len(summary)
    print(f"  investors with 6+ SIPs: {total}")
    print(f"  at-risk (gap > 35 days): {at_risk} ({at_risk/total*100:.1f}%)")
    print(summary.head(5).to_string(index=False))

    out = f"{PROCESSED}/sip_continuity.csv"
    summary.to_csv(out, index=False)
    print(f"saved -> {out}")
    return summary


# ── TASK 5: Fund Recommender ───────────────────────────────────────────────
# investor gives their risk appetite, we return top 3 funds by Sharpe
# matching that risk level — simple version of how robo-advisors work
def recommend_funds(fund_master):
    """
    Print the top-3 funds by Sharpe ratio for each of the three standard
    investor risk-appetite tiers (Low / Moderate / High). A quick, printable
    companion to the standalone, importable recommender.py module.
    """
    print("\n--- Task 5: Fund Recommender ---")

    perf_path = f"{PROCESSED}/clean_scheme_performance.csv"
    if not os.path.exists(perf_path):
        perf_path = f"{PROCESSED}/sharpe_values.csv"

    perf = pd.read_csv(perf_path)

 # only merge columns that are missing
    missing_cols = [c for c in ["scheme_name", "fund_house", "risk_category"]
                    if c not in perf.columns]
    if missing_cols:
        merge_cols = ["amfi_code"] + missing_cols
        perf = perf.merge(fund_master[merge_cols], on="amfi_code", how="left")

    def get_recommendation(risk_appetite):
        risk_map = {
            "Low":      ["Low"],
            "Moderate": ["Moderate", "Moderately High"],
            "High":     ["High", "Very High"],
        }
        grades   = risk_map.get(risk_appetite, ["Moderate"])
        filtered = perf[perf["risk_category"].isin(grades)].copy()

        if filtered.empty:
            print(f"  no funds found for: {risk_appetite}")
            return None

        cols = ["scheme_name", "fund_house", "sharpe_ratio", "risk_category"]
        if "return_3yr_pct" in filtered.columns:
            cols.insert(3, "return_3yr_pct")

        top3 = filtered.nlargest(3, "sharpe_ratio")[cols].reset_index(drop=True)
        top3.index += 1
        return top3

    for appetite in ["Low", "Moderate", "High"]:
        print(f"\n  Recommended for {appetite} risk investor:")
        result = get_recommendation(appetite)
        if result is not None:
            print(result.to_string())


# ── TASK 6: Sector HHI Concentration ─────────────────────────────────────
# HHI = sum of (sector weight squared)
# high HHI = portfolio too concentrated in one sector = risky
def sector_hhi(holdings, fund_master):
    """
    Compute the Herfindahl-Hirschman Index of sector weights for each
    equity fund's portfolio holdings: HHI = sum(sector_weight_i ^ 2).
    Higher HHI means a more sector-concentrated (less diversified)
    portfolio. Classifies each fund High/Moderate/Low and saves both
    sector_hhi.csv and charts/sector_hhi_chart.png.
    """
    print("\n--- Task 6: Sector HHI ---")

    if holdings is None:
        print("  no holdings data, skipping")
        return None

    results = []

    for code, group in holdings.groupby("amfi_code"):
        total_weight = group["weight_pct"].sum()
        if total_weight == 0:
            continue

        sector_weights = group.groupby("sector")["weight_pct"].sum() / total_weight
        hhi            = (sector_weights ** 2).sum()
        top_sector     = sector_weights.idxmax()
        top_weight     = sector_weights.max()

        results.append({
            "amfi_code":          code,
            "hhi":                round(hhi, 4),
            "top_sector":         top_sector,
            "top_sector_weight":  round(top_weight * 100, 2),
            "num_sectors":        len(sector_weights),
            "concentration":      "High" if hhi > 0.25 else "Moderate" if hhi > 0.15 else "Low"
        })

    hhi_df = pd.DataFrame(results)
    hhi_df = hhi_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house"]],
        on="amfi_code", how="left"
    )
    hhi_df = hhi_df.sort_values("hhi", ascending=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ["#d62728" if h > 0.25 else "#ff7f0e" if h > 0.15 else "#2ca02c"
              for h in hhi_df["hhi"]]
    names = [n[:25] for n in hhi_df["scheme_name"]]
    bars  = ax.bar(names, hhi_df["hhi"], color=colors, alpha=0.8)
    ax.bar_label(bars, fmt="%.3f", padding=2, fontsize=8)
    ax.axhline(y=0.25, color="red",    linestyle="--", alpha=0.6, label="High (0.25)")
    ax.axhline(y=0.15, color="orange", linestyle="--", alpha=0.6, label="Moderate (0.15)")
    ax.set_title("Sector Concentration (HHI) by Fund", fontsize=13, fontweight="bold")
    ax.set_ylabel("HHI Score")
    ax.legend(fontsize=9)
    ax.grid(True, axis="y", alpha=0.25)
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()

    plt.savefig(f"{CHARTS}/sector_hhi_chart.png", dpi=150, bbox_inches="tight")
    plt.close()

    out = f"{PROCESSED}/sector_hhi.csv"
    hhi_df.to_csv(out, index=False)
    print(hhi_df[["scheme_name", "hhi", "top_sector", "concentration"]].head(5).to_string(index=False))
    print(f"... saved {len(hhi_df)} funds -> {out}")
    return hhi_df


def main():
    print("=" * 55)
    print("  Day 6 — Advanced Analytics + Risk Metrics")
    print("=" * 55)

    nav, txn, fund_master, holdings = load_data()

    compute_var_cvar(nav, fund_master)
    rolling_sharpe_chart(nav, fund_master)
    cohort_analysis(txn, fund_master)
    sip_continuity(txn)
    recommend_funds(fund_master)
    sector_hhi(holdings, fund_master)

    print("\n" + "=" * 55)
    print("  all done! check data/processed/ and charts/")
    print("=" * 55)


if __name__ == "__main__":
    main()
