from dataclasses import asdict, dataclass


@dataclass
class College:
    """Entity – same role as a JPA @Entity College class."""

    id: int | None
    college_name: str
    college_code: str
    branch_name: str
    branch_code: str
    place: str
    district: str
    cutoff_rank: int
    fee: int
    gender: str
    category: str
    phase: str

    def to_dict(self):
        return asdict(self)
