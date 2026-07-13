# data/

## data/raw/

The 10 original AMFI-style source datasets, untouched, plus one live-fetched
extra:

| File | Grain | Rows |
|---|---|---|
| `01_fund_master.csv` | 1 row per scheme | 40 |
| `02_nav_history.csv` | Fund × Date | 46,000 |
| `03_aum_by_fund_house.csv` | Fund house × Quarter | 90 |
| `04_monthly_sip_inflows.csv` | Month (industry) | 48 |
| `05_category_inflows.csv` | Category × Month | 144 |
| `06_industry_folio_count.csv` | Month (industry) | 21 |
| `07_scheme_performance.csv` | 1 row per scheme | 40 |
| `08_investor_transactions.csv` | 1 row per transaction | 32,778 |
| `09_portfolio_holdings.csv` | Fund × Stock holding | 322 |
| `10_benchmark_indices.csv` | Index × Date | 8,050 |
| `hdfc_top100_live_nav.csv` | Fund × Date | Fetched via `scripts/live_nav_fetch.py` (optional, needs internet) |

Never edit these by hand — they're the source of truth. All cleaning
happens in `scripts/clean_data.py` and writes to `data/processed/`.

## data/processed/

Everything here is generated — nothing is hand-edited. Two kinds of file:

**Cleaned 1:1 copies of the raw data** (`clean_*.csv`, produced by
`scripts/clean_data.py`): standardised dtypes, de-duplicated, invalid rows
dropped. Same grain as their raw counterpart.

**Derived analytics outputs** (produced by `scripts/performance_analytics.py`
and `scripts/advanced_analytics.py`):

| File | Produced by | Contents |
|---|---|---|
| `returns_computed.csv` | performance_analytics.py | Daily + annualised returns per fund |
| `cagr_report.csv` | performance_analytics.py | 1/3/5-year CAGR per fund |
| `sharpe_values.csv` | performance_analytics.py | Annualised Sharpe ratio per fund |
| `sortino_values.csv` | performance_analytics.py | Annualised Sortino ratio per fund |
| `alpha_beta.csv` | performance_analytics.py | Alpha/Beta vs. benchmark per fund |
| `max_drawdown.csv` | performance_analytics.py | Worst peak-to-trough NAV decline per fund |
| `fund_scorecard.csv` | performance_analytics.py | Composite 0-100 score blending the above |
| `var_cvar_report.csv` | advanced_analytics.py | Historical VaR/CVaR (95%, 99%) per fund |
| `cohort_analysis.csv` | advanced_analytics.py | Investor behaviour by first-transaction-year cohort |
| `sip_continuity.csv` | advanced_analytics.py | SIP persistency / at-risk flagging per investor |
| `sector_hhi.csv` | advanced_analytics.py | Sector concentration (HHI) per equity fund |

To regenerate everything in this folder from scratch:
`python run_pipeline.py` from the project root.
