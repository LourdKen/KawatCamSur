import sqlite3

conn = sqlite3.connect("kawatcamsur.db")

result = conn.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name = 'connection_requests'
""").fetchone()

print("Table found:", result)

conn.close()