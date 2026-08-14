# Small utility script that prints row counts from both the SQLite and MySQL databases
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'session_1.settings'

import django
django.setup()

from django.db import connections

# First up, peek at the SQLite database
print("=== Checking SQLite ===")
old_settings = django.conf.settings.DATABASES
django.conf.settings.DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(os.path.dirname(os.path.dirname(__file__)), 'db.sqlite3'),
    }
}

# Tally up the rows in every SQLite table
import sqlite3
conn = sqlite3.connect('../db.sqlite3')
cursor = conn.cursor()
tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for t in tables:
    name = t[0]
    count = cursor.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(f"{name}: {count} rows")
conn.close()

# Now do the same for MySQL
print("\n=== Checking MySQL ===")
mysql_conn = MySQLdb.connect(host='localhost', user='root', passwd='', port=3306, db='soumadip_db')
mysql_cursor = mysql_conn.cursor()
tables = mysql_cursor.execute("SHOW TABLES")
tables = mysql_cursor.fetchall()
for t in tables:
    name = t[0]
    count = mysql_cursor.execute(f"SELECT COUNT(*) FROM {name}")
    count = mysql_cursor.fetchone()[0]
    print(f"{name}: {count} rows")
mysql_conn.close()
