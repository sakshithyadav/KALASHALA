from models.college import College
from database.db import get_connection


class CollegeRepository:
    """Repository – same role as JpaRepository<College, Long>."""

    def _row_to_college(self, row) -> College:
        return College(
            id=row["id"],
            college_name=row["college_name"],
            college_code=row["college_code"],
            branch_name=row["branch_name"],
            branch_code=row["branch_code"],
            place=row["place"],
            district=row["district"],
            cutoff_rank=row["cutoff_rank"],
            fee=row["fee"],
            gender=row["gender"],
            category=row["category"],
            phase=row["phase"],
        )

    def count(self) -> int:
        with get_connection() as connection:
            row = connection.execute("SELECT COUNT(*) AS total FROM colleges").fetchone()
            return int(row["total"])

    def save_all(self, colleges: list[College]) -> None:
        with get_connection() as connection:
            connection.executemany(
                """
                INSERT INTO colleges (
                    college_name, college_code, branch_name, branch_code,
                    place, district, cutoff_rank, fee, gender, category, phase
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        college.college_name,
                        college.college_code,
                        college.branch_name,
                        college.branch_code,
                        college.place,
                        college.district,
                        college.cutoff_rank,
                        college.fee,
                        college.gender,
                        college.category,
                        college.phase,
                    )
                    for college in colleges
                ],
            )
            connection.commit()

    def find_predicted(
        self,
        rank: int,
        gender: str,
        category: str,
        phase: str,
        branch_codes: list[str],
    ) -> list[College]:
        if not branch_codes:
            return []

        placeholders = ", ".join("?" for _ in branch_codes)
        query = f"""
            SELECT * FROM colleges
            WHERE gender = ?
              AND category = ?
              AND phase = ?
              AND branch_code IN ({placeholders})
              AND cutoff_rank >= ?
            ORDER BY cutoff_rank ASC
        """
        params = [gender, category, phase, *branch_codes, rank]

        with get_connection() as connection:
            rows = connection.execute(query, params).fetchall()
            return [self._row_to_college(row) for row in rows]

    def find_all(self) -> list[College]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM colleges ORDER BY cutoff_rank ASC"
            ).fetchall()
            return [self._row_to_college(row) for row in rows]
