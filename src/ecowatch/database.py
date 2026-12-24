
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "database" / "ecowatch.sqlite"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialise_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                tree_id TEXT NOT NULL,
                survey_date TEXT NOT NULL,
                common_name TEXT,
                scientific_name TEXT,
                health_status TEXT NOT NULL,
                height_m REAL NOT NULL,
                canopy_diameter_m REAL NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                notes TEXT,
                observer TEXT,
                source_type TEXT NOT NULL,
                PRIMARY KEY (tree_id, survey_date)
            )
        """)
