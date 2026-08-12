"""Student model definition with validation rules."""

from dataclasses import dataclass, asdict
from typing import Dict

MIN_MARKS = 0.0
MAX_MARKS = 100.0
MIN_YEAR = 1
MAX_YEAR = 5


class ValidationError(ValueError):
    """Raised when a student record fails validation."""


@dataclass
class Student:
    """A single student record.

    Fields required by the assignment:
        student_id, name, branch, year, marks
    """

    student_id: str
    name: str
    branch: str
    year: int
    marks: float

    def __post_init__(self) -> None:
        """Validate field values after construction."""
        student_id = str(self.student_id).strip()
        name = str(self.name).strip()
        branch = str(self.branch).strip()

        if not student_id:
            raise ValidationError("Student ID cannot be empty.")
        if not name:
            raise ValidationError("Name cannot be empty.")
        if not branch:
            raise ValidationError("Branch cannot be empty.")

        try:
            year = int(self.year)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Year must be a whole number.") from exc
        if year < MIN_YEAR or year > MAX_YEAR:
            raise ValidationError(
                f"Year must be between {MIN_YEAR} and {MAX_YEAR}."
            )

        try:
            marks = float(self.marks)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Marks must be a number.") from exc
        if marks < MIN_MARKS or marks > MAX_MARKS:
            raise ValidationError(
                f"Marks must be between {MIN_MARKS} and {MAX_MARKS}."
            )

        self.student_id = student_id
        self.name = name
        self.branch = branch
        self.year = year
        self.marks = marks

    def to_dict(self) -> Dict:
        """Serialize to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def create(
        cls,
        student_id: str,
        name: str,
        branch: str,
        year: int,
        marks: float,
    ) -> "Student":
        """Explicit factory method (validation runs via __post_init__)."""
        return cls(
            student_id=student_id,
            name=name,
            branch=branch,
            year=year,
            marks=marks,
        )

    @classmethod
    def from_dict(cls, data: Dict) -> "Student":
        """Deserialize from a dictionary."""
        if not isinstance(data, dict):
            raise ValidationError("Student record must be a dictionary.")
        return cls(
            student_id=data.get("student_id"),
            name=data.get("name"),
            branch=data.get("branch"),
            year=data.get("year"),
            marks=data.get("marks"),
        )

    def __str__(self) -> str:
        return (
            f"{self.student_id} | {self.name} | {self.branch} "
            f"| Year {self.year} | {self.marks:.2f}"
        )
