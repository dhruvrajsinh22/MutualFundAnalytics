# sql/

## schema.sql

Defines the star-schema SQLite warehouse loaded by `scripts/load_database.py`
into `database/bluestock_mf.db`:

- **2 dimension tables:** `dim_fund` (one row per scheme — fund house,
  category, risk grade, etc.) and `dim_date` (one row per calendar date,
  2020-01-01 through 2027-12-31, with year/month/quarter/day-of-week/
  is_weekday pre-computed — join any fact table to it on `date` to group by
  quarter, month name, or weekday without repeating date-math in every query).
- **9 fact tables:** `fact_nav`, `fact_aum`, `fact_sip`,
  `fact_category_inflows`, `fact_folio`, `fact_performance`,
  `fact_transactions`, `fact_holdings`, `fact_benchmark` — each linked back
  to `dim_fund` via `amfi_code`.

All tables use `CREATE TABLE IF NOT EXISTS`, so re-running the schema
against an existing database is safe and won't error on already-created
tables. `dim_date` is populated automatically by
`scripts/load_database.py` on every run (2,922 rows).

## queries.sql

11 reference analytical queries against the warehouse, written during Day 2
to validate the schema and demonstrate common analysis patterns:

1. Top 5 funds by AUM
2. Average monthly NAV
3. SIP inflow year-over-year growth
4. Transactions by state
5. Funds with expense ratio below 1%
6. Top 5 best-performing funds (5-year return)
7. Average investment by age group
8. Transaction summary by payment mode
9. Top 10 portfolio sectors
10. Benchmark performance summary
11. Quarterly average NAV via a `dim_date` join

Run these directly against `database/bluestock_mf.db` with any SQLite
client, or see `scripts/test_queries.py` for a couple of them run from
Python.
