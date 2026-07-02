# Bluestock Mutual Fund Analytics

# Data Dictionary

## Project Overview

This document describes the structure of the Bluestock Mutual Fund Analytics SQLite database. It includes the business definition, data type, and source for each table and column used in the project.



# Table: dim_fund

**Source File:** `01_fund_master.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| amfi_code | INTEGER | Unique AMFI code identifying each mutual fund scheme (Primary Key). |
| fund_house | TEXT | Asset Management Company (AMC) managing the scheme. |
| scheme_name | TEXT | Name of the mutual fund scheme. |
| category | TEXT | Primary fund category (Equity, Debt, Hybrid, etc.). |
| sub_category | TEXT | Detailed scheme classification. |
| plan | TEXT | Scheme plan (Regular/Direct). |
| launch_date | DATE | Date when the scheme was launched. |
| benchmark | TEXT | Benchmark index used for comparison. |
| expense_ratio_pct | REAL | Annual expense ratio charged by the AMC. |
| exit_load_pct | REAL | Exit load percentage charged on redemption. |
| min_sip_amount | INTEGER | Minimum amount required for SIP investment. |
| min_lumpsum_amount | INTEGER | Minimum lump sum investment amount. |
| fund_manager | TEXT | Fund manager responsible for the scheme. |
| risk_category | TEXT | Risk classification of the scheme. |
| sebi_category_code | TEXT | SEBI category code assigned to the scheme. |



# Table: fact_nav

**Source File:** `02_nav_history.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| nav_id | INTEGER | Auto-generated Primary Key. |
| amfi_code | INTEGER | Mutual fund identifier (Foreign Key). |
| nav_date | DATE | Date of NAV. |
| nav | REAL | Net Asset Value of the mutual fund scheme. |

---

# Table: fact_aum

**Source File:** `03_aum_by_fund_house.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| aum_id | INTEGER | Auto-generated Primary Key. |
| date | DATE | Reporting date. |
| fund_house | TEXT | Name of Asset Management Company. |
| aum_lakh_crore | REAL | AUM in lakh crore. |
| aum_crore | INTEGER | Assets Under Management in crore INR. |
| num_schemes | INTEGER | Number of schemes managed by the AMC. |

---

# Table: fact_sip

**Source File:** `04_monthly_sip_inflows.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| sip_id | INTEGER | Auto-generated Primary Key. |
| month | DATE | Month of SIP data. |
| sip_inflow_crore | REAL | Total SIP inflow during the month. |
| active_sip_accounts_crore | REAL | Number of active SIP accounts. |
| new_sip_accounts_lakh | REAL | Newly registered SIP accounts. |
| sip_aum_lakh_crore | REAL | SIP Assets Under Management. |
| yoy_growth_pct | REAL | Year-over-Year SIP growth percentage. |

---

# Table: fact_category_inflows

**Source File:** `05_category_inflows.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| inflow_id | INTEGER | Auto-generated Primary Key. |
| month | DATE | Reporting month. |
| category | TEXT | Mutual fund category. |
| net_inflow_crore | REAL | Net investment inflow for the category. |

---

# Table: fact_folio

**Source File:** `06_industry_folio_count.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| folio_id | INTEGER | Auto-generated Primary Key. |
| month | DATE | Reporting month. |
| total_folios_crore | REAL | Total folios in the mutual fund industry. |
| equity_folios_crore | REAL | Equity fund folios. |
| debt_folios_crore | REAL | Debt fund folios. |
| hybrid_folios_crore | REAL | Hybrid fund folios. |
| others_folios_crore | REAL | Other category folios. |

---

# Table: fact_performance

**Source File:** `07_scheme_performance.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| performance_id | INTEGER | Auto-generated Primary Key. |
| amfi_code | INTEGER | Mutual fund identifier (Foreign Key). |
| return_1yr_pct | REAL | One-year return percentage. |
| return_3yr_pct | REAL | Three-year return percentage. |
| return_5yr_pct | REAL | Five-year return percentage. |
| benchmark_3yr_pct | REAL | Benchmark three-year return. |
| alpha | REAL | Alpha performance measure. |
| beta | REAL | Beta risk measure. |
| sharpe_ratio | REAL | Sharpe ratio. |
| sortino_ratio | REAL | Sortino ratio. |
| std_dev_ann_pct | REAL | Annualized standard deviation. |
| max_drawdown_pct | REAL | Maximum drawdown percentage. |
| aum_crore | INTEGER | Scheme Assets Under Management. |
| expense_ratio_pct | REAL | Scheme expense ratio. |
| morningstar_rating | INTEGER | Morningstar rating. |
| risk_grade | TEXT | Risk grade assigned to the scheme. |

---

# Table: fact_transactions

**Source File:** `08_investor_transactions.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| transaction_id | INTEGER | Auto-generated Primary Key. |
| investor_id | TEXT | Unique investor identifier. |
| transaction_date | DATE | Date of transaction. |
| amfi_code | INTEGER | Mutual fund identifier (Foreign Key). |
| transaction_type | TEXT | SIP, Lumpsum, or Redemption. |
| amount_inr | REAL | Transaction amount in INR. |
| state | TEXT | Investor state. |
| city | TEXT | Investor city. |
| city_tier | TEXT | Tier classification of the city. |
| age_group | TEXT | Investor age group. |
| gender | TEXT | Investor gender. |
| annual_income_lakh | REAL | Annual income in lakh INR. |
| payment_mode | TEXT | Mode of payment. |
| kyc_status | TEXT | KYC verification status. |

---

# Table: fact_holdings

**Source File:** `09_portfolio_holdings.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| holding_id | INTEGER | Auto-generated Primary Key. |
| amfi_code | INTEGER | Mutual fund identifier (Foreign Key). |
| stock_symbol | TEXT | NSE/BSE stock symbol. |
| stock_name | TEXT | Company name. |
| sector | TEXT | Industry sector. |
| weight_pct | REAL | Portfolio weight percentage. |
| market_value_cr | REAL | Market value in crore INR. |
| current_price_inr | REAL | Current stock price in INR. |
| portfolio_date | DATE | Portfolio reporting date. |

---

# Table: fact_benchmark

**Source File:** `10_benchmark_indices.csv`

| Column | Data Type | Description |
|---------|-----------|-------------|
| benchmark_id | INTEGER | Auto-generated Primary Key. |
| date | DATE | Trading date. |
| index_name | TEXT | Benchmark index name. |
| close_value | REAL | Closing index value. |

---

# Database Summary

| Table | Source File |
|--------|-------------|
| dim_fund | 01_fund_master.csv |
| fact_nav | 02_nav_history.csv |
| fact_aum | 03_aum_by_fund_house.csv |
| fact_sip | 04_monthly_sip_inflows.csv |
| fact_category_inflows | 05_category_inflows.csv |
| fact_folio | 06_industry_folio_count.csv |
| fact_performance | 07_scheme_performance.csv |
| fact_transactions | 08_investor_transactions.csv |
| fact_holdings | 09_portfolio_holdings.csv |
| fact_benchmark | 10_benchmark_indices.csv |

---

**Prepared For:** Bluestock Fintech – Mutual Fund Analytics Capstone

**Author:** Dhruvrajsinh Jadeja

**Database:** SQLite (`bluestock_mf.db`)