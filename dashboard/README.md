# dashboard/

The interactive Power BI dashboard for this project.

| File | Description |
|---|---|
| `bluestock_mf_dashboard.pbix` | Power BI Desktop source file — 4 pages, cross-filterable by fund house, category, plan, state, age group, and city tier |
| `dashboard.pdf` | Static 4-page PDF export of the dashboard (used in `Final_Report.pdf` and the presentation deck) |

## Pages

1. **Industry Overview** — Total AUM, SIP inflow, folios, schemes; industry AUM trend 2022–2025
2. **Fund Performance** — Fund return-vs-risk scatter, NAV performance trend, full fund scorecard table
3. **Investor Behaviour** — State-wise transaction volume, transaction-type mix, age-group investment patterns
4. **SIP Inflow vs. Market Trend** — SIP inflow vs. Nifty 50, top-5 categories by net inflow, YoY SIP account growth, category inflows by month

## Opening

Open `bluestock_mf_dashboard.pbix` in Power BI Desktop (free). The dashboard
reads from the cleaned CSVs in `data/processed/` — if you've regenerated
that folder via `run_pipeline.py`, refresh the data source in Power BI to
pick up the latest numbers.

To publish this dashboard publicly, see the "Deployment" section of the
root `README.md`.
