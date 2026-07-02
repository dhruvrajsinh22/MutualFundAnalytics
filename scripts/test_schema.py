import sqlite3

# Create database
conn = sqlite3.connect("bluestock_mf.db")

cursor = conn.cursor()

# Read schema
with open("sql/schema.sql", "r") as f:
    schema = f.read()

# Execute schema
cursor.executescript(schema)

print("✅ Schema created successfully!")

# Show tables
cursor.execute("""
SELECT name
FROM sqlite_master
WHERE type='table';
""")

tables = cursor.fetchall()

print("\nTables Created:")

for table in tables:
    print("-", table[0])

conn.commit()
conn.close()