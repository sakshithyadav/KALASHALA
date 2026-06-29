from dataclasses import dataclass, field


@dataclass
class PredictionRequest:
    """DTO – same role as a Java PredictionRequest record/class."""

    rank: int
    gender: str
    category: str
    phase: str
    branches: list[str] = field(default_factory=list)

    def validate(self) -> list[str]:
        errors = []
        if self.rank <= 0:
            errors.append("Rank must be a positive number.")
        if not self.branches:
            errors.append("Select at least one branch.")
        if self.gender not in ("Male", "Female"):
            errors.append("Invalid gender.")
        return errors
