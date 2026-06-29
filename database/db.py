import sqlite3

from config import DATA_DIR, DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS colleges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_name TEXT NOT NULL,
                college_code TEXT NOT NULL,
                branch_name TEXT NOT NULL,
                branch_code TEXT NOT NULL,
                place TEXT NOT NULL,
                district TEXT NOT NULL,
                cutoff_rank INTEGER NOT NULL,
                fee INTEGER NOT NULL,
                gender TEXT NOT NULL,
                category TEXT NOT NULL,
                phase TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_college_filter "
            "ON colleges (gender, category, phase, branch_code, cutoff_rank)"
        )
        connection.commit()
