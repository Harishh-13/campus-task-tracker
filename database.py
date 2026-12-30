import os
import sqlite3

folder = os.path.dirname(os.path.abspath(__file__))
connection = sqlite3.connect(os.path.join(folder, "tasks.db"))

connection.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    subject TEXT,
    deadline TEXT NOT NULL,
    completed INTEGER DEFAULT 0
)
""")

connection.commit()
connection.close()
print("Database is ready!")