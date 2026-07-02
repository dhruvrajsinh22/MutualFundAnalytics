-- ============================================================
-- Bluestock Mutual Fund Analytics
-- Day 2 - Analytical SQL Queries
-- ============================================================

---------------------------------------------------------------
-- Query 1 : Top 5 Funds by AUM
---------------------------------------------------------------
SELECT
    d.scheme_name,
    d.fund_house,
    p.aum_crore
FROM fact_performance p
JOIN dim_fund d
ON p.amfi_code = d.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

---------------------------------------------------------------
-- Query 2 : Average Monthly NAV
---------------------------------------------------------------
SELECT
    strftime('%Y-%m', nav_date) AS month,
    ROUND(AVG(nav),2) AS average_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

---------------------------------------------------------------
-- Query 3 : SIP Inflow Year-over-Year Growth
---------------------------------------------------------------
SELECT
    month,
    sip_inflow_crore,
    yoy_growth_pct
FROM fact_sip
ORDER BY month;

---------------------------------------------------------------
-- Query 4 : Transactions by State
---------------------------------------------------------------
SELECT
    state,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr),2) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

---------------------------------------------------------------
-- Query 5 : Funds with Expense Ratio below 1%
---------------------------------------------------------------
SELECT
    scheme_name,
    fund_house,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct;

---------------------------------------------------------------
-- Query 6 : Top 5 Best Performing Funds (5-Year Return)
---------------------------------------------------------------
SELECT
    d.scheme_name,
    p.return_5yr_pct
FROM fact_performance p
JOIN dim_fund d
ON p.amfi_code=d.amfi_code
ORDER BY p.return_5yr_pct DESC
LIMIT 5;

---------------------------------------------------------------
-- Query 7 : Average Investment by Age Group
---------------------------------------------------------------
SELECT
    age_group,
    ROUND(AVG(amount_inr),2) AS average_amount
FROM fact_transactions
GROUP BY age_group
ORDER BY average_amount DESC;

---------------------------------------------------------------
-- Query 8 : Transaction Summary by Payment Mode
---------------------------------------------------------------
SELECT
    payment_mode,
    COUNT(*) AS transactions,
    ROUND(SUM(amount_inr),2) AS total_amount
FROM fact_transactions
GROUP BY payment_mode
ORDER BY total_amount DESC;

---------------------------------------------------------------
-- Query 9 : Top 10 Portfolio Sectors
---------------------------------------------------------------
SELECT
    sector,
    ROUND(SUM(weight_pct),2) AS total_weight
FROM fact_holdings
GROUP BY sector
ORDER BY total_weight DESC
LIMIT 10;

---------------------------------------------------------------
-- Query 10 : Benchmark Performance Summary
---------------------------------------------------------------
SELECT
    index_name,
    ROUND(MIN(close_value),2) AS minimum_close,
    ROUND(MAX(close_value),2) AS maximum_close,
    ROUND(AVG(close_value),2) AS average_close
FROM fact_benchmark
GROUP BY index_name
ORDER BY average_close DESC;