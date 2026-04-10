import sqlite3
import pandas as pd
import random

# Load dataset (skip bad rows)
df = pd.read_csv("books.csv", on_bad_lines='skip')

# Keep only needed columns
df = df[['title', 'authors']]

# Take only first 1000 rows (faster)
df = df.head(1000)

# Convert to lowercase (important for search)
df['title'] = df['title'].str.lower()

# Connect to database
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    available INTEGER
)
""")

# Insert data
for _, row in df.iterrows():
    title = row['title']
    author = row['authors']
    available = random.randint(0, 1)  # random availability

    cursor.execute(
        "INSERT INTO books (title, author, available) VALUES (?, ?, ?)",
        (title, author, available)
    )

conn.commit()
conn.close()

print("Database created successfully from dataset ✅")