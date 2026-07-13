# database/

Contains `bluestock_mf.db`, the project's SQLite data warehouse.

This file is **generated, not committed manually** — it's created fresh
each time you run `python scripts/load_database.py` (or the full
`python run_pipeline.py`), which drops any existing database, recreates
the schema from `sql/schema.sql`, and reloads every table from
`data/processed/*.csv`.

If you're setting up this project fresh (e.g. after `git clone`), this
folder will be empty until you run the pipeline once. See the root
`README.md` for setup steps.

## Schema

Star schema: 2 dimension tables (`dim_fund`, `dim_date`) + 9 fact tables
(`fact_nav`, `fact_aum`, `fact_sip`, `fact_category_inflows`, `fact_folio`,
`fact_performance`, `fact_transactions`, `fact_holdings`,
`fact_benchmark`). Fact tables join to `dim_fund` on `amfi_code`; any fact
table with a date column can join to `dim_date` on `date` to group by
year/quarter/month name/weekday without repeating date-math in every
query. Full definitions in `sql/schema.sql`.
