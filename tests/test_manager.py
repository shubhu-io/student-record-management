import pytest

from src.manager import StudentManager, DuplicateStudentError, StudentNotFoundError
from src.storage import JsonStorage
from src.student import Student, ValidationError


@pytest.fixture
def manager(tmp_path):
    storage = JsonStorage(str(tmp_path / "students.json"))
    return StudentManager(storage)


def make_student(sid="S001", name="Alice", branch="CSE", year=2, marks=87.5):
    return Student.create(sid, name, branch, year, marks)


def test_add_and_count(manager):
    manager.add_student(make_student())
    assert manager.count == 1
    assert manager.get_by_id("S001").name == "Alice"


def test_duplicate_id_rejected(manager):
    manager.add_student(make_student())
    with pytest.raises(DuplicateStudentError):
        manager.add_student(make_student("S001", "Bob"))


def test_get_by_id_missing_returns_none(manager):
    assert manager.get_by_id("NOPE") is None


def test_update_student(manager):
    manager.add_student(make_student())
    updated = manager.update_student("S001", marks=95.0, branch="ECE")
    assert updated.marks == 95.0
    assert updated.branch == "ECE"
    assert updated.student_id == "S001"
    assert manager.get_by_id("S001").marks == 95.0


def test_update_invalid_marks_rejected(manager):
    manager.add_student(make_student())
    with pytest.raises(ValidationError):
        manager.update_student("S001", marks=150.0)


def test_update_missing_student_raises(manager):
    with pytest.raises(StudentNotFoundError):
        manager.update_student("NOPE", name="X")


def test_update_unknown_field_raises(manager):
    manager.add_student(make_student())
    with pytest.raises(ValueError):
        manager.update_student("S001", address="123 St")


def test_delete_student(manager):
    manager.add_student(make_student())
    manager.delete_student("S001")
    assert manager.count == 0
    with pytest.raises(StudentNotFoundError):
        manager.delete_student("S001")


def test_search_by_name_and_id(manager):
    manager.add_student(make_student("S001", "Alice"))
    manager.add_student(make_student("S002", "Bob"))
    assert len(manager.search("ali")) == 1
    assert len(manager.search("S00")) == 2
    assert len(manager.search("zzz")) == 0


def test_persistence_across_instances(tmp_path):
    path = str(tmp_path / "students.json")
    manager1 = StudentManager(JsonStorage(path))
    manager1.add_student(make_student())
    manager2 = StudentManager(JsonStorage(path))
    assert manager2.count == 1
    assert manager2.get_by_id("S001").name == "Alice"
