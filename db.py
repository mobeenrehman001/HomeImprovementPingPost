
import sqlite3
from pathlib import Path


# Database location
DATABASE_PATH = (
    Path(__file__).resolve().parent
    / "database"
    / "leads.db"
)


# Create database tables
def initialize_database():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    try:

        # Leads table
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

        # Buyers table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS buyers (
                buyer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                buyer_name TEXT NOT NULL,
                zip_codes TEXT NOT NULL,
                project_types TEXT NOT NULL,
                bid_amount REAL NOT NULL,
                active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Ping bids table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ping_bids (
                bid_id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL,
                buyer_id INTEGER NOT NULL,
                bid_amount REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id),
                FOREIGN KEY (buyer_id) REFERENCES buyers(buyer_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


# Get database connection
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# Initialize database automatically
initialize_database()
