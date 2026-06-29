from constants import BRANCH_CODES, CATEGORIES, GENDERS, PHASES
from models.college import College
from models.prediction_request import PredictionRequest
from repositories.college_repository import CollegeRepository


class CollegeService:
    """Service layer – same role as @Service CollegeService in Spring Boot."""

    def __init__(self, repository: CollegeRepository | None = None):
        self.repository = repository or CollegeRepository()

    def get_form_options(self) -> dict:
        return {
            "branches": BRANCH_CODES,
            "categories": CATEGORIES,
            "genders": GENDERS,
            "phases": PHASES,
        }

    def predict(self, request: PredictionRequest) -> tuple[list[College], list[str]]:
        errors = request.validate()
        if errors:
            return [], errors

        normalized_branches = [branch.upper() for branch in request.branches]
        colleges = self.repository.find_predicted(
            rank=request.rank,
            gender=request.gender,
            category=request.category,
            phase=request.phase,
            branch_codes=normalized_branches,
        )
        return colleges, []

    def get_all_colleges(self) -> list[College]:
        return self.repository.find_all()
