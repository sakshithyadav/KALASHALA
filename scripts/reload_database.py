"""Delete SQLite DB and reload from data/colleges.csv"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import DATABASE_PATH
from database.db import init_database
from services.data_loader_service import DataLoaderService


def main():
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
        print(f"Removed {DATABASE_PATH.name}")

    init_database()
    count = DataLoaderService().load_from_csv()
    print(f"Loaded {count} college records from CSV.")


if __name__ == "__main__":
    main()
