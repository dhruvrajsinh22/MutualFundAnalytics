"""
performance_analytics.py
Day 4 - Fund Performance Analytics

What this file does:
- Loads NAV history from our database
- Computes all performance metrics (returns, sharpe, alpha etc.)
- Saves results as CSVs in data/processed/
- Generates benchmark chart in charts/

Run from project root: python scripts/performance_analytics.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # needed when running as script (not notebook)
import matplotlib.pyplot as plt
from scipy import stats
from sqlalchemy import create_engine

# ── where our files are ────────────────────────────────────────────────────
DB_PATH       = "database/bluestock_mf.db"
PROCESSED     = "data/processed"
CHARTS        = "charts"

os.makedirs(PROCESSED, exist_ok=True)
os.makedirs(CHARTS, exist_ok=True)

# RBI repo rate is around 6.5% per year
# we convert it to daily because our NAV data is daily
RISK_FREE_DAILY = 0.065 / 252


# ─────────────────────────────────────────────────────────────────────────
# load data from sqlite database
# if database doesn't work, falls back to CSVs
# ─────────────────────────────────────────────────────────────────────────
def load_all_data():
    """
    Load NAV history, fund master, and benchmark data.

    Tries the SQLite warehouse first; falls back to the cleaned CSVs in
    data/processed/ if the database read fails for any reason.
    """
    engine = create_engine(f"sqlite:///{DB_PATH}")

    try:
        nav_df = pd.read_sql("SELECT * FROM fact_nav", engine)
        print("loaded nav from database")
    except Exception:
        nav_df = pd.read_csv(f"{PROCESSED}/clean_nav_history.csv")
        print("loaded nav from CSV (database failed)")

    try:
        fund_master = pd.read_sql("SELECT * FROM dim_fund", engine)
    except Exception:
        fund_master = pd.read_csv(f"{PROCESSED}/clean_fund_master.csv")

    try:
        benchmark = pd.read_sql("SELECT * FROM fact_benchmark_prices", engine)
    except Exception:
        benchmark = pd.read_csv(f"{PROCESSED}/clean_benchmark_indices.csv")

    # fix column name - sometimes it's nav_date, sometimes date
    if "nav_date" in nav_df.columns:
        nav_df = nav_df.rename(columns={"nav_date": "date"})

    # parse dates properly
    nav_df["date"]    = pd.to_datetime(nav_df["date"], errors="coerce")
    benchmark["date"] = pd.to_datetime(benchmark["date"], errors="coerce")

    # sort so calculations work correctly
    nav_df    = nav_df.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    benchmark = benchmark.sort_values("date").reset_index(drop=True)

    print(f"nav rows: {len(nav_df)}, funds: {nav_df['amfi_code'].nunique()}")
    return nav_df, fund_master, benchmark


# ─────────────────────────────────────────────────────────────────────────
# TASK 1 - Daily Returns
#
# daily_return = (today's NAV / yesterday's NAV) - 1
# this tells us how much the fund moved each day in percentage
#
# annualised return = pretend this daily growth happened for 252 trading days
# 252 because there are roughly 252 trading days in a year (not 365)
# ─────────────────────────────────────────────────────────────────────────
def compute_daily_returns(nav_df):
    """
    Compute per-fund daily returns and annualised return from NAV history.

    daily_return = (today's NAV / yesterday's NAV) - 1
    annualised_return = (product of all (1+r)) ^ (252/n) - 1, using the
    standard ~252 trading-day convention. Funds with fewer than 10 return
    observations get a null annualised return (not enough data to be
    meaningful). Writes returns_computed.csv.
    """
    print("\n--- Task 1: Daily Returns ---")

    nav_df = nav_df.copy()

    # pct_change gives us daily % change per fund
    # groupby is important so we don't accidentally compare
    # last row of fund A with first row of fund B
    nav_df["daily_return"] = nav_df.groupby("amfi_code")["nav"].pct_change()

    # now calculate annualised return for each fund
    # formula: (product of all (1+r)) ^ (252/n) - 1
    annualised_list = []

    for code, group in nav_df.groupby("amfi_code"):
        r = group["daily_return"].dropna()
        n = len(r)
        if n < 10:
            ann_return = None
        else:
            ann_return = round((1 + r).prod() ** (252 / n) - 1, 6)

        annualised_list.append({
            "amfi_code": code,
            "annualised_return": ann_return
        })

    ann_df = pd.DataFrame(annualised_list)

    # attach annualised return back to the main dataframe
    nav_df = nav_df.merge(ann_df, on="amfi_code", how="left")

    nav_df.to_csv(f"{PROCESSED}/returns_computed.csv", index=False)
    print(f"saved returns_computed.csv — shape: {nav_df.shape}")
    return nav_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 2 - CAGR (Compound Annual Growth Rate)
#
# CAGR = (ending NAV / starting NAV) ^ (1 / years) - 1
#
# we calculate this for 3 time windows: 1yr, 3yr, 5yr
# this lets us compare short-term vs long-term performance
# ─────────────────────────────────────────────────────────────────────────
def compute_cagr(nav_df, fund_master):
    """
    Compute 1/3/5-year CAGR per fund from NAV history.

    CAGR = (ending NAV / starting NAV) ^ (1 / years) - 1, computed over
    each trailing window independently so short- and long-term performance
    can be compared side by side. Writes cagr_report.csv.
    """
    print("\n--- Task 2: CAGR ---")

    latest_date = nav_df["date"].max()

    results = []

    for code, group in nav_df.groupby("amfi_code"):
        group = group.sort_values("date")

        row = {"amfi_code": code}

        # calculate CAGR for each period
        for label, years in [("cagr_1yr", 1), ("cagr_3yr", 3), ("cagr_5yr", 5)]:
            start_date = latest_date - pd.DateOffset(years=years)
            period_data = group[group["date"] >= start_date]

            # need at least a few data points
            if len(period_data) < 5:
                row[label] = None
                continue

            start_nav = period_data.iloc[0]["nav"]
            end_nav   = period_data.iloc[-1]["nav"]
            actual_years = (period_data.iloc[-1]["date"] - period_data.iloc[0]["date"]).days / 365.25

            if start_nav <= 0 or actual_years <= 0:
                row[label] = None
            else:
                cagr = (end_nav / start_nav) ** (1 / actual_years) - 1
                row[label] = round(cagr, 6)

        results.append(row)

    cagr_df = pd.DataFrame(results)

    # add fund name and house for readability
    cagr_df = cagr_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category"]],
        on="amfi_code",
        how="left"
    )

    cagr_df.to_csv(f"{PROCESSED}/cagr_report.csv", index=False)
    print(cagr_df[["scheme_name", "cagr_1yr", "cagr_3yr", "cagr_5yr"]].head(5).to_string(index=False))
    print(f"... saved {len(cagr_df)} funds -> cagr_report.csv")
    return cagr_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 3 - Sharpe Ratio
#
# Sharpe = (average daily return - risk free rate) / std dev of returns
# then multiply by sqrt(252) to annualise it
#
# higher sharpe = better risk-adjusted return
# anything above 1 is generally considered good
# ─────────────────────────────────────────────────────────────────────────
def compute_sharpe(nav_with_returns, fund_master):
    """
    Compute annualised Sharpe ratio per fund.

    Sharpe = (mean daily excess return / std dev of daily returns) * sqrt(252).
    Excess return uses a fixed daily risk-free rate (RISK_FREE_DAILY, based
    on a ~6.5% annual RBI repo-rate assumption). Funds with fewer than 30
    return observations or zero volatility get a null Sharpe. Writes
    sharpe_values.csv.
    """
    print("\n--- Task 3: Sharpe Ratio ---")

    results = []

    for code, group in nav_with_returns.groupby("amfi_code"):
        r = group["daily_return"].dropna()

        if len(r) < 30:  # need enough data for the number to be meaningful
            results.append({"amfi_code": code, "sharpe_ratio": None})
            continue

        excess_return = r - RISK_FREE_DAILY
        std_dev = r.std()

        if std_dev == 0:
            results.append({"amfi_code": code, "sharpe_ratio": None})
            continue

        sharpe = (excess_return.mean() / std_dev) * np.sqrt(252)
        results.append({"amfi_code": code, "sharpe_ratio": round(sharpe, 4)})

    sharpe_df = pd.DataFrame(results)
    sharpe_df = sharpe_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house"]],
        on="amfi_code", how="left"
    )

    sharpe_df.to_csv(f"{PROCESSED}/sharpe_values.csv", index=False)
    print(sharpe_df[["scheme_name", "sharpe_ratio"]].head(5).to_string(index=False))
    print(f"... saved {len(sharpe_df)} funds -> sharpe_values.csv")
    return sharpe_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 4 - Sortino Ratio
#
# same idea as Sharpe but we only look at downside volatility
# (only count the bad days when return was negative)
# because investors don't mind when returns go UP
#
# Sortino = annualised excess return / downside std dev
# ─────────────────────────────────────────────────────────────────────────
def compute_sortino(nav_with_returns, fund_master):
    """
    Compute annualised Sortino ratio per fund.

    Like Sharpe, but volatility is measured only over downside (negative)
    return days, since investors aren't penalised for upside swings.
    Sortino = annualised excess return / annualised downside std dev.
    Writes sortino_values.csv.
    """
    print("\n--- Task 4: Sortino Ratio ---")

    results = []

    for code, group in nav_with_returns.groupby("amfi_code"):
        r = group["daily_return"].dropna()

        if len(r) < 30:
            results.append({"amfi_code": code, "sortino_ratio": None})
            continue

        excess_return = r - RISK_FREE_DAILY

        # only negative return days (downside)
        negative_days = r[r < 0]

        if len(negative_days) == 0:
            results.append({"amfi_code": code, "sortino_ratio": None})
            continue

        downside_std = negative_days.std() * np.sqrt(252)
        annualised_excess = excess_return.mean() * 252

        if downside_std == 0:
            results.append({"amfi_code": code, "sortino_ratio": None})
            continue

        sortino = annualised_excess / downside_std
        results.append({"amfi_code": code, "sortino_ratio": round(sortino, 4)})

    sortino_df = pd.DataFrame(results)
    sortino_df = sortino_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house"]],
        on="amfi_code", how="left"
    )

    sortino_df.to_csv(f"{PROCESSED}/sortino_values.csv", index=False)
    print(sortino_df[["scheme_name", "sortino_ratio"]].head(5).to_string(index=False))
    print(f"... saved {len(sortino_df)} funds -> sortino_values.csv")
    return sortino_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 5 - Alpha and Beta
#
# we draw a regression line between:
#   x = benchmark daily returns (nifty)
#   y = fund daily returns
#
# slope of that line = BETA
#   beta > 1 means fund moves more than market
#   beta < 1 means fund is less volatile than market
#
# intercept of that line (annualised) = ALPHA
#   positive alpha = fund manager added value beyond what market gave
# ─────────────────────────────────────────────────────────────────────────
def compute_alpha_beta(nav_with_returns, benchmark, fund_master):
    """
    Compute Alpha and Beta per fund via linear regression against a benchmark.

    Regresses each fund's daily returns (y) against the chosen benchmark's
    daily returns (x, preferring NIFTY100 then NIFTY50). The regression
    slope is Beta (systematic market exposure); the annualised intercept
    is Alpha (manager skill beyond what the market explains). Funds with
    fewer than 30 overlapping return observations get null values. Writes
    alpha_beta.csv.
    """
    print("\n--- Task 5: Alpha & Beta ---")

    # pick which benchmark index to use
    available_indices = benchmark["index_name"].unique()
    print(f"available benchmarks: {available_indices}")

    # prefer nifty 100, else use whatever is there
    if "NIFTY100" in available_indices:
        chosen_index = "NIFTY100"
    elif "NIFTY50" in available_indices:
        chosen_index = "NIFTY50"
    else:
        chosen_index = available_indices[0]

    print(f"using: {chosen_index}")

    bench_data = benchmark[benchmark["index_name"] == chosen_index].copy()
    bench_data = bench_data.sort_values("date")
    bench_data["bench_return"] = bench_data["close_value"].pct_change()
    bench_data = bench_data.dropna(subset=["bench_return"])

    results = []

    for code, group in nav_with_returns.groupby("amfi_code"):
        fund_returns = group[["date", "daily_return"]].dropna()

        # merge fund returns with benchmark returns on same dates
        merged = fund_returns.merge(bench_data[["date", "bench_return"]], on="date")

        if len(merged) < 30:
            results.append({
                "amfi_code": code,
                "alpha": None, "beta": None, "r_squared": None
            })
            continue

        # linear regression - scipy does the math for us
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            merged["bench_return"],
            merged["daily_return"]
        )

        results.append({
            "amfi_code": code,
            "beta":      round(slope, 4),
            "alpha":     round(intercept * 252, 6),  # multiply by 252 to annualise
            "r_squared": round(r_value ** 2, 4),
            "benchmark_used": chosen_index
        })

    ab_df = pd.DataFrame(results)
    ab_df = ab_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category"]],
        on="amfi_code", how="left"
    )

    ab_df.to_csv(f"{PROCESSED}/alpha_beta.csv", index=False)
    print(ab_df[["scheme_name", "alpha", "beta", "r_squared"]].head(5).to_string(index=False))
    print(f"... saved {len(ab_df)} funds -> alpha_beta.csv")
    return ab_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 6 - Maximum Drawdown
#
# drawdown = how far has the NAV fallen from its all-time high at any point
# max drawdown = the worst such fall in the entire history
#
# example: NAV peaked at 200, then fell to 140 = drawdown of -30%
# tells investors "this is the worst pain you might have felt"
# ─────────────────────────────────────────────────────────────────────────
def compute_max_drawdown(nav_df, fund_master):
    """
    Compute maximum drawdown per fund: the worst peak-to-trough NAV decline.

    At each point, drawdown = current NAV / running-max NAV - 1. Max
    drawdown is the minimum (most negative) of this series, along with the
    date it occurred. Writes max_drawdown.csv.
    """
    print("\n--- Task 6: Maximum Drawdown ---")

    results = []

    for code, group in nav_df.groupby("amfi_code"):
        group = group.sort_values("date")

        # running maximum - at each point, what was the highest NAV ever seen
        running_max = group["nav"].cummax()

        # drawdown at each point = current / peak - 1
        drawdown = group["nav"] / running_max - 1

        max_dd = drawdown.min()

        # when was the worst point
        worst_idx = drawdown.idxmin()
        worst_date = group.loc[worst_idx, "date"] if worst_idx in group.index else None

        results.append({
            "amfi_code":    code,
            "max_drawdown": round(max_dd, 6),
            "worst_date":   worst_date
        })

    dd_df = pd.DataFrame(results)
    dd_df = dd_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category"]],
        on="amfi_code", how="left"
    )

    # sort worst to best
    dd_df = dd_df.sort_values("max_drawdown").reset_index(drop=True)

    dd_df.to_csv(f"{PROCESSED}/max_drawdown.csv", index=False)
    print(dd_df[["scheme_name", "max_drawdown", "worst_date"]].head(5).to_string(index=False))
    print(f"... saved {len(dd_df)} funds -> max_drawdown.csv")
    return dd_df


# ─────────────────────────────────────────────────────────────────────────
# TASK 7 - Fund Scorecard
#
# we want one number to rank all funds
# approach: rank each fund on 5 metrics, then take weighted average
#
# weights:
#   30% - 3yr CAGR (most important - did it make money?)
#   25% - Sharpe ratio (was the return worth the risk?)
#   20% - Alpha (did manager add value vs market?)
#   15% - Expense ratio (lower is better - inverse rank)
#   10% - Max drawdown (smaller loss is better - inverse rank)
# ─────────────────────────────────────────────────────────────────────────
def build_scorecard(cagr_df, sharpe_df, ab_df, dd_df, fund_master):
    """
    Build a single 0-100 composite score per fund from 5 weighted metrics.

    Each metric is converted to a percentile rank (0-1) across all funds,
    then combined as: 30% 3yr CAGR + 25% Sharpe + 20% Alpha + 15% expense
    ratio (inverse, lower is better) + 10% max drawdown (inverse, smaller
    loss is better). Writes fund_scorecard.csv, ranked best to worst.
    """
    print("\n--- Task 7: Fund Scorecard ---")

    # start with fund master as base
    sc = fund_master[["amfi_code", "scheme_name", "fund_house",
                       "category", "expense_ratio_pct"]].copy()

    # merge all our computed metrics in
    sc = sc.merge(cagr_df[["amfi_code", "cagr_3yr"]],      on="amfi_code", how="left")
    sc = sc.merge(sharpe_df[["amfi_code", "sharpe_ratio"]], on="amfi_code", how="left")
    sc = sc.merge(ab_df[["amfi_code", "alpha"]],            on="amfi_code", how="left")
    sc = sc.merge(dd_df[["amfi_code", "max_drawdown"]],     on="amfi_code", how="left")

    total_funds = len(sc)

    # rank each metric - rank() gives 1 to N, we convert to 0-1 percentile
    sc["rank_3yr_return"]  = sc["cagr_3yr"].rank(ascending=True,  na_option="bottom") / total_funds
    sc["rank_sharpe"]      = sc["sharpe_ratio"].rank(ascending=True, na_option="bottom") / total_funds
    sc["rank_alpha"]       = sc["alpha"].rank(ascending=True,  na_option="bottom") / total_funds

    # for expense ratio - lower is better so we flip with ascending=False
    sc["rank_expense"]     = sc["expense_ratio_pct"].rank(ascending=False, na_option="bottom") / total_funds

    # for max drawdown - less negative is better so ascending=False
    sc["rank_max_dd"]      = sc["max_drawdown"].rank(ascending=False, na_option="bottom") / total_funds

    # weighted composite score out of 100
    sc["composite_score"] = (
        0.30 * sc["rank_3yr_return"] +
        0.25 * sc["rank_sharpe"] +
        0.20 * sc["rank_alpha"] +
        0.15 * sc["rank_expense"] +
        0.10 * sc["rank_max_dd"]
    ) * 100

    sc["composite_score"] = sc["composite_score"].round(2)
    sc = sc.sort_values("composite_score", ascending=False).reset_index(drop=True)
    sc.index = sc.index + 1  # rank starts from 1

    sc.to_csv(f"{PROCESSED}/fund_scorecard.csv")
    print(sc[["scheme_name", "cagr_3yr", "sharpe_ratio",
              "alpha", "expense_ratio_pct", "max_drawdown",
              "composite_score"]].head(5).to_string())
    print(f"... saved {len(sc)} funds -> fund_scorecard.csv")
    return sc


# ─────────────────────────────────────────────────────────────────────────
# TASK 8 - Benchmark Comparison Chart
#
# visual chart showing top 5 funds vs nifty 50 over 3 years
# we normalise everything to 100 at start so they're comparable
# also show tracking error = how much each fund deviates from benchmark daily
# ─────────────────────────────────────────────────────────────────────────
def plot_benchmark_chart(nav_with_returns, benchmark, scorecard):
    """
    Plot the top-5 scorecard funds vs. Nifty 50 over a trailing 3-year window.

    Produces a 2-panel chart: (1) normalised NAV performance (base=100) for
    each fund plus the benchmark, and (2) each fund's annualised tracking
    error vs. the benchmark. Saves charts/benchmark_chart.png.
    """
    print("\n--- Task 8: Benchmark Chart ---")

    end_date   = nav_with_returns["date"].max()
    start_date = end_date - pd.DateOffset(years=3)

    top5 = scorecard.head(5)
    top5_codes = top5["amfi_code"].tolist()
    top5_names = top5["scheme_name"].tolist()

    # pick nifty 50 as the main benchmark for this chart
    indices = benchmark["index_name"].unique()
    main_index = "NIFTY50" if "NIFTY50" in indices else indices[0]

    bench_3yr = benchmark[
        (benchmark["index_name"] == main_index) &
        (benchmark["date"] >= start_date)
    ].sort_values("date").copy()

    bench_3yr["bench_return"] = bench_3yr["close_value"].pct_change()

    # set up a 2-panel chart
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 11))
    fig.suptitle("Top 5 Funds vs Benchmark — 3 Year Performance",
                 fontsize=14, fontweight="bold")

    colors = ["#2196F3", "#FF5722", "#4CAF50", "#9C27B0", "#FF9800"]

    # ── top chart: normalised performance ────────────────────────────────
    for i, (code, name) in enumerate(zip(top5_codes, top5_names)):
        fund_data = nav_with_returns[
            (nav_with_returns["amfi_code"] == code) &
            (nav_with_returns["date"] >= start_date)
        ].sort_values("date")

        if len(fund_data) == 0:
            continue

        base_nav = fund_data.iloc[0]["nav"]
        normalised = fund_data["nav"] / base_nav * 100

        # shorten long names so they fit in legend
        short_name = name[:30] + "..." if len(name) > 30 else name
        ax1.plot(fund_data["date"], normalised, label=short_name,
                 color=colors[i], linewidth=2)

    # plot benchmark on same chart
    if len(bench_3yr) > 0:
        base_bench = bench_3yr.iloc[0]["close_value"]
        ax1.plot(bench_3yr["date"], bench_3yr["close_value"] / base_bench * 100,
                 label=main_index, color="black", linestyle="--",
                 linewidth=1.8, alpha=0.8)

    ax1.set_title("Normalised Returns (Start = 100)", fontsize=11)
    ax1.set_ylabel("Index Value (Base 100)")
    ax1.legend(loc="upper left", fontsize=8)
    ax1.grid(True, alpha=0.25)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=25)

    # ── bottom chart: tracking error bars ────────────────────────────────
    tracking_errors = []
    te_labels = []

    for i, (code, name) in enumerate(zip(top5_codes, top5_names)):
        fund_ret = nav_with_returns[
            (nav_with_returns["amfi_code"] == code) &
            (nav_with_returns["date"] >= start_date)
        ][["date", "daily_return"]].dropna()

        merged = fund_ret.merge(bench_3yr[["date", "bench_return"]], on="date")

        if len(merged) < 20:
            continue

        # tracking error = std dev of (fund return - benchmark return) * sqrt(252)
        diff = merged["daily_return"] - merged["bench_return"]
        te = diff.std() * np.sqrt(252) * 100   # convert to %

        tracking_errors.append(round(te, 2))
        short = name[:22] + "..." if len(name) > 22 else name
        te_labels.append(short)

    if tracking_errors:
        bars = ax2.barh(te_labels, tracking_errors,
                        color=colors[:len(te_labels)], alpha=0.75, height=0.5)
        ax2.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=9)

    ax2.set_title(f"Annualised Tracking Error vs {main_index} (%)", fontsize=11)
    ax2.set_xlabel("Tracking Error (%)")
    ax2.grid(True, axis="x", alpha=0.25)

    plt.tight_layout()
    out_path = f"{CHARTS}/benchmark_chart.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"chart saved → {out_path}")


# ─────────────────────────────────────────────────────────────────────────
# run everything
# ─────────────────────────────────────────────────────────────────────────
def main():
    print("=" * 55)
    print("  Day 4 — Fund Performance Analytics")
    print("=" * 55)

    nav_df, fund_master, benchmark = load_all_data()

    nav_with_returns = compute_daily_returns(nav_df)
    cagr_df          = compute_cagr(nav_df, fund_master)
    sharpe_df        = compute_sharpe(nav_with_returns, fund_master)
    sortino_df       = compute_sortino(nav_with_returns, fund_master)
    ab_df            = compute_alpha_beta(nav_with_returns, benchmark, fund_master)
    dd_df            = compute_max_drawdown(nav_df, fund_master)
    scorecard        = build_scorecard(cagr_df, sharpe_df, ab_df, dd_df, fund_master)
    plot_benchmark_chart(nav_with_returns, benchmark, scorecard)

    print("\n" + "=" * 55)
    print("  all done! check data/processed/ and charts/")
    print("=" * 55)


if __name__ == "__main__":
    main()
