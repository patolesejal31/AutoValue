import sqlite3

conn = sqlite3.connect("autovalue.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT,
email TEXT,
password TEXT,
age INTEGER,
gender TEXT,
location TEXT
)
""")

conn.commit()
conn.close()

print("Users table created")