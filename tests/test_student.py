import pytest

from src.student import Student, ValidationError, MIN_MARKS, MAX_MARKS, MIN_YEAR, MAX_YEAR


def test_valid_student():
    student = Student.create("S001", "Alice", "CSE", 2, 87.5)
    assert student.student_id == "S001"
    assert student.name == "Alice"
    assert student.branch == "CSE"
    assert student.year == 2
    assert student.marks == 87.5


def test_whitespace_stripped():
    student = Student.create("  S001  ", "  Alice  ", "  CSE  ", 2, 87.5)
    assert student.student_id == "S001"
    assert student.name == "Alice"
    assert student.branch == "CSE"


def test_empty_id_rejected():
    with pytest.raises(ValidationError):
        Student.create("", "Alice", "CSE", 2, 87.5)


def test_empty_name_rejected():
    with pytest.raises(ValidationError):
        Student.create("S001", "   ", "CSE", 2, 87.5)


def test_empty_branch_rejected():
    with pytest.raises(ValidationError):
        Student.create("S001", "Alice", "", 2, 87.5)


@pytest.mark.parametrize("year", [0, 6, -1, "abc", None])
def test_invalid_year_rejected(year):
    with pytest.raises(ValidationError):
        Student.create("S001", "Alice", "CSE", year, 87.5)


@pytest.mark.parametrize("year", [MIN_YEAR, MAX_YEAR])
def test_boundary_years_accepted(year):
    student = Student.create("S001", "Alice", "CSE", year, 87.5)
    assert student.year == year


@pytest.mark.parametrize("marks", [MIN_MARKS - 1, MAX_MARKS + 1, "abc", None])
def test_invalid_marks_rejected(marks):
    with pytest.raises(ValidationError):
        Student.create("S001", "Alice", "CSE", 2, marks)


@pytest.mark.parametrize("marks", [MIN_MARKS, MAX_MARKS, 0.0, 100.0])
def test_boundary_marks_accepted(marks):
    student = Student.create("S001", "Alice", "CSE", 2, marks)
    assert student.marks == marks


def test_to_dict_and_from_dict_roundtrip():
    student = Student.create("S001", "Alice", "CSE", 2, 87.5)
    data = student.to_dict()
    assert data == {
        "student_id": "S001",
        "name": "Alice",
        "branch": "CSE",
        "year": 2,
        "marks": 87.5,
    }
    restored = Student.from_dict(data)
    assert restored == student


def test_from_dict_missing_field_rejected():
    with pytest.raises(ValidationError):
        Student.from_dict({"student_id": "S001", "name": "Alice"})
