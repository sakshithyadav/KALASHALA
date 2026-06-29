import csv

from config import COLLEGES_CSV
from database.db import get_connection
from models.college import College
from repositories.college_repository import CollegeRepository


class DataLoaderService:
    """Loads CSV into DB on startup – like Spring Boot data.sql / CommandLineRunner."""

    def __init__(self, repository: CollegeRepository | None = None):
        self.repository = repository or CollegeRepository()

    def load_if_empty(self) -> int:
        if self.repository.count() > 0:
            return 0
        return self.load_from_csv()

    def load_from_csv(self) -> int:
        if not COLLEGES_CSV.exists():
            return 0

        colleges: list[College] = []
        with COLLEGES_CSV.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                colleges.append(
                    College(
                        id=None,
                        college_name=row["college_name"],
                        college_code=row["college_code"],
                        branch_name=row["branch_name"],
                        branch_code=row["branch_code"],
                        place=row["place"],
                        district=row["district"],
                        cutoff_rank=int(row["cutoff_rank"]),
                        fee=int(row["fee"]),
                        gender=row["gender"],
                        category=row["category"],
                        phase=row["phase"],
                    )
                )

        self.repository.save_all(colleges)
        return len(colleges)

    def clear_all(self) -> None:
        with get_connection() as connection:
            connection.execute("DELETE FROM colleges")
            connection.commit()

    def reload_from_csv(self) -> int:
        self.clear_all()
        return self.load_from_csv()
