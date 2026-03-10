from sqlalchemy import create_engine, text

DATABASE_URL = "sqlite:///customer_lifecycle.db"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    future=True
)

def initialize_database():

    with engine.begin() as conn:

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            signup_date TIMESTAMP,
            current_status TEXT
        )
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS customer_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            event_type TEXT,
            event_time TIMESTAMP
        )
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS lifecycle_summary (
            customer_id INTEGER PRIMARY KEY,
            signup_date TIMESTAMP,
            activation_date TIMESTAMP,
            churn_date TIMESTAMP
        )
        """))