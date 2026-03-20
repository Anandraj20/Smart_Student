import sqlite3
from datetime import datetime

# Connect or create database
conn = sqlite3.connect("database.db")
c = conn.cursor()

# Create users table
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT,
    password TEXT NOT NULL,
    role TEXT
)
""")

# Insert admin user
c.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
          ('admin', 'admin@gmail.com', 'admin123', 'admin'))

# Insert student user
c.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
          ('S101', 'student1@gmail.com', 'pass123', 'student'))

# Create students table
c.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll_number TEXT UNIQUE NOT NULL,
    email TEXT,
    course TEXT,
    created_at TEXT
)
""")

# Insert sample student
c.execute("INSERT INTO students (name, roll_number, email, course, created_at) VALUES (?, ?, ?, ?, ?)",
          ('John Doe', 'S101', 'student1@gmail.com', 'Math', datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

conn.commit()
conn.close()
print("Database created and tables initialized!")
