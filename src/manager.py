"""StudentManager: CRUD operations over the student collection."""

from typing import List, Optional

from .storage import JsonStorage, StorageError
from .student import Student, ValidationError


class DuplicateStudentError(ValueError):
    """Raised when adding a student with an existing ID."""


class StudentNotFoundError(KeyError):
    """Raised when a requested student ID does not exist."""


class StudentManager:
    """Manages a collection of Student records persisted to JSON."""

    def __init__(self, storage: JsonStorage) -> None:
        self._storage = storage
        self._students: List[Student] = []
        self.load()

    def load(self) -> None:
        """Reload students from persistent storage."""
        records = self._storage.load()
        students: List[Student] = []
        for record in records:
            try:
                students.append(Student.from_dict(record))
            except ValidationError:
                continue
        self._students = students

    def save(self) -> None:
        """Persist the current collection."""
        self._storage.save([student.to_dict() for student in self._students])

    @property
    def count(self) -> int:
        """Number of students in the collection."""
        return len(self._students)

    def get_by_id(self, student_id: str) -> Optional[Student]:
        """Return the student with the given ID or None."""
        target = student_id.strip()
        for student in self._students:
            if student.student_id == target:
                return student
        return None

    def add_student(self, student: Student) -> Student:
        """Add a new student. Raises DuplicateStudentError on duplicate ID."""
        if self.get_by_id(student.student_id) is not None:
            raise DuplicateStudentError(
                f"A student with ID '{student.student_id}' already exists."
            )
        self._students.append(student)
        self.save()
        return student

    def update_student(self, student_id: str, **fields) -> Student:
        """Update editable fields of an existing student.

        Editable fields: name, branch, year, marks (student_id is immutable).
        """
        student = self.get_by_id(student_id)
        if student is None:
            raise StudentNotFoundError(f"No student with ID '{student_id}'.")

        editable = {"name", "branch", "year", "marks"}
        unknown = set(fields) - editable
        if unknown:
            raise ValueError(f"Unknown fields: {sorted(unknown)}")

        # Build candidate values and validate through Student.create.
        candidate = {
            "student_id": student.student_id,
            "name": fields.get("name", student.name),
            "branch": fields.get("branch", student.branch),
            "year": fields.get("year", student.year),
            "marks": fields.get("marks", student.marks),
        }
        updated = Student.create(**candidate)

        index = self._students.index(student)
        self._students[index] = updated
        self.save()
        return updated

    def delete_student(self, student_id: str) -> Student:
        """Delete the student with the given ID."""
        student = self.get_by_id(student_id)
        if student is None:
            raise StudentNotFoundError(f"No student with ID '{student_id}'.")
        self._students.remove(student)
        self.save()
        return student

    def search(self, term: str) -> List[Student]:
        """Search students by ID or name (case-insensitive substring)."""
        needle = term.strip().lower()
        if not needle:
            return []
        return [
            student
            for student in self._students
            if needle in student.student_id.lower() or needle in student.name.lower()
        ]

    def all_students(self) -> List[Student]:
        """Return a copy of all students."""
        return list(self._students)

    def summarize(self) -> dict:
        """Summary statistics over the collection."""
        if not self._students:
            return {
                "total": 0,
                "average": 0.0,
                "max_marks": None,
                "min_marks": None,
                "branches": {},
            }
        marks = [student.marks for student in self._students]
        branch_counts: dict = {}
        for student in self._students:
            branch_counts[student.branch] = branch_counts.get(student.branch, 0) + 1
        return {
            "total": len(self._students),
            "average": round(sum(marks) / len(marks), 2),
            "max_marks": max(marks),
            "min_marks": min(marks),
            "branches": dict(
                sorted(branch_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
        }
