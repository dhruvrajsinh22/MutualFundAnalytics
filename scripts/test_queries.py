import sqlite3

conn = sqlite3.connect("bluestock_mf.db")
cursor = conn.cursor()

queries = [

"""
SELECT
    d.scheme_name,
    d.fund_house,
    p.aum_crore
FROM fact_performance p
JOIN dim_fund d
ON p.amfi_code = d.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5
""",

"""
SELECT
strftime('%Y-%m',nav_date),
AVG(nav)
FROM fact_nav
GROUP BY strftime('%Y-%m',nav_date);
"""

]

for i, q in enumerate(queries, start=1):

    print("="*60)
    print(f"Query {i}")

    cursor.execute(q)

    rows = cursor.fetchall()

    for row in rows[:5]:
        print(row)

conn.close()