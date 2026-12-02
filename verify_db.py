
import sqlite3

# Connect to SQLite database
conn = sqlite3.connect("data/tataplay.db")
cursor = conn.cursor()

print("DATABASE VERIFICATION")
print("-" * 40)

# Display all tables
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table';
""")

tables = cursor.fetchall()

print("\nTables available in database:")

for table in tables:
    table_name = table[0]
    print(f"\nTable: {table_name}")

    # Display number of records
    cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')
    count = cursor.fetchone()[0]

    print("Total records:", count)

    # Display column names
    cursor.execute(f'PRAGMA table_info("{table_name}")')
    columns = cursor.fetchall()

    print("Columns:")
    for column in columns:
        print("-", column[1])

conn.close()

print("\nDatabase verification completed.")
