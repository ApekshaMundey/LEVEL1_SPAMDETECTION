import sqlite3

# 1. Connect to SQLite DB (creates file if not exists)
conn = sqlite3.connect("spam_logs.db")

# 2. Create cursor
cursor = conn.cursor()

# 3. Create table
cursor.execute("""
CREATE TABLE prediction_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    message TEXT,
    prediction TEXT,
    confidence REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# 4. Save changes
conn.commit()

# 5. Close connection
conn.close()

print("Database and table created successfully")
