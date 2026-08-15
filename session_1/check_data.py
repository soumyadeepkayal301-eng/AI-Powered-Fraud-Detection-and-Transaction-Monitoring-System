# Small utility script that prints row counts from both the SQLite and MySQL databases
import os
import sqlite3

import MySQLdb

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLITE_PATH = os.path.join(BASE_DIR, 'session_1', 'db.sqlite3')

# First up, peek at the SQLite database
print("=== Checking SQLite ===")
if os.path.exists(SQLITE_PATH):
    conn = sqlite3.connect(SQLITE_PATH)
    cursor = conn.cursor()
    tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    for t in tables:
        name = t[0]
        count = cursor.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"{name}: {count} rows")
    conn.close()
else:
    print("db.sqlite3 not found — skipping.")

# Now do the same for MySQL
print("\n=== Checking MySQL ===")
mysql_conn = MySQLdb.connect(host='localhost', user='root', passwd='', port=3306, db='soumadip_db')
mysql_cursor = mysql_conn.cursor()
mysql_cursor.execute("SHOW TABLES")
tables = mysql_cursor.fetchall()
for t in tables:
    name = t[0]
    mysql_cursor.execute(f"SELECT COUNT(*) FROM {name}")
    count = mysql_cursor.fetchone()[0]
    print(f"{name}: {count} rows")
mysql_conn.close()
