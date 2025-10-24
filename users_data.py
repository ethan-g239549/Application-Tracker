import sqlite3

DB_NAME = "applications.db"

def create_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company TEXT NOT NULL,
                    position TEXT NOT NULL,
                    date_applied TEXT,
                    status TEXT
                    )
                    """)
    conn.commit()
    conn.close()

def save_application(app_data):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO applications (company, position, date_applied, status)
        VALUES (?, ?, ?, ?)
        """, (app_data["companyName"], app_data["jobTitle"], app_data["dateApplied"], app_data["status"]))
    conn.commit()
    conn.close()














        