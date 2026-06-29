import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "kalashala.db"
COLLEGES_CSV = DATA_DIR / "colleges.csv"

SECRET_KEY = os.environ.get("SECRET_KEY", "kalashala-dev-key-change-in-production")
DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
