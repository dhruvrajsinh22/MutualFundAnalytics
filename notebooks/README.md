# notebooks/

Interactive, narrative versions of the analysis — same underlying logic as
the scripts in `scripts/`, but with inline charts, commentary, and markdown
explanations. Best for exploring results and reasoning; use `run_pipeline.py`
or the individual scripts if you just want to regenerate output files.

| Notebook | Day | Covers |
|---|---|---|
| `EDA_Analysis.ipynb` | 3 | Exploratory analysis: fund/industry trends, category patterns, investor demographics and behaviour |
| `Performance_Analytics.ipynb` | 4 | CAGR, Sharpe, Sortino, Alpha/Beta, Max Drawdown, composite fund scorecard, benchmark comparison |
| `Advanced_analytics.ipynb` | 6 | VaR/CVaR, rolling 90-day Sharpe, investor cohort analysis, SIP continuity, fund recommender, sector HHI, key insights |

## Subfolders

- `charts/` — chart images referenced/produced by these notebooks (a working
  copy; the canonical, most current set of charts lives in the project-root
  `charts/` folder).
- `data/` — local data used during notebook development. For the current,
  canonical cleaned/derived data, use `data/processed/` at the project root.

## Running

Open with Jupyter (`jupyter notebook` or `jupyter lab` from the project
root) or in VS Code with the Jupyter extension. Each notebook reads from
`data/processed/` and `database/bluestock_mf.db` at the project root, so
run `python run_pipeline.py` first if those don't exist yet.
