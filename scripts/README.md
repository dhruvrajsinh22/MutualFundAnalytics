# scripts/

All Python scripts for the Bluestock Mutual Fund Analytics pipeline. Run
everything at once with `python run_pipeline.py` from the project root, or
run any script here individually — each is self-contained and can be run
from the project root as `python scripts/<name>.py`.

## Pipeline scripts (run automatically by `run_pipeline.py`)

| Script | Day | Purpose |
|---|---|---|
| `clean_data.py` | 1-2 | Cleans all 10 raw datasets → `data/processed/*.csv` |
| `validate_amfi_codes.py` | 1 | QA gate: confirms every fund has NAV history before loading |
| `load_database.py` | 2 | Loads cleaned CSVs into the SQLite warehouse (`database/bluestock_mf.db`), verifies row counts |
| `performance_analytics.py` | 4 | CAGR, Sharpe, Sortino, Alpha/Beta, Max Drawdown, composite scorecard, benchmark chart |
| `advanced_analytics.py` | 6 | VaR/CVaR, rolling 90-day Sharpe, investor cohort analysis, SIP continuity, sector HHI |
| `recommender.py` | 6 | Fund recommendation engine (Low/Moderate/High risk appetite → top 3 funds by Sharpe) |

`recommender.py` doubles as a standalone tool: run it directly
(`python scripts/recommender.py`) and it drops into an interactive prompt
after the demo output. When called from `run_pipeline.py` (non-interactive),
it automatically skips the prompt and just prints the three risk-tier demos.

## Dev / diagnostic utilities (run manually, not part of the pipeline)

| Script | Purpose |
|---|---|
| `data_ingestion.py` | Quick shape + null-count summary of every raw CSV |
| `inspect_data.py` | Deeper per-file profile (dtypes, nulls, duplicates, head) for every raw CSV |
| `explore_fund_master.py` | Lists distinct values in the fund master's categorical columns |
| `live_nav_fetch.py` | Pulls live NAV history from the mfapi.in API: HDFC Top 100 (Day 1 Task 4) plus 5 named schemes — 119551, 120503, 118632, 119092, 120841 (Day 1 Task 5). Needs internet |
| `test_schema.py` | Creates/verifies the SQLite schema on its own, without loading data |
| `test_queries.py` | Runs a couple of sanity-check SQL queries against the warehouse |

These are kept because they're genuinely useful for debugging, but they
either require conditions the automated pipeline shouldn't depend on
(internet access, an already-populated database) or they overlap with a
pipeline step and exist mainly for quick manual spot-checks.

## Conventions

- All scripts assume they're run **from the project root** (paths like
  `data/raw/...` are relative to the repo root, not to `scripts/`).
- Every script has a module docstring at the top explaining what it does,
  which day/task it maps to, and how to run it.
- Pipeline scripts expose their logic as importable functions
  (`clean_all()`, `main()`, etc.) so `run_pipeline.py` can call them
  directly instead of shelling out.
