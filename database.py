
import sqlite3
from pathlib import Path

# Locate the project folder
BASE_DIR = Path(__file__).resolve().parent

# Database file location
DATABASE_PATH = BASE_DIR / "database" / "leads.db"


# Create database and leads table
def initialize_database():

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            zip_code TEXT NOT NULL,
            project_type TEXT NOT NULL,
            homeowner TEXT NOT NULL,
            timeline TEXT NOT NULL,
            consent INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# Connect to the database
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# Initialize database automatically
initialize_database()
