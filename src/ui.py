"""Console user interface for the Student Record Management app."""

from typing import Callable, List, Optional

from .manager import StudentManager, DuplicateStudentError, StudentNotFoundError
from .student import Student, ValidationError
from .storage import StorageError

MAX_MARKS = 100.0

_ask: Callable[[str], str] = input


def _read_text(prompt: str) -> str:
    return _ask(prompt).strip()


def _read_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = _read_text(prompt)
        try:
            value = int(raw)
        except ValueError:
            print(f"  Invalid input. Please enter a whole number between {low} and {high}.")
            continue
        if low <= value <= high:
            return value
        print(f"  Invalid input. Please enter a number between {low} and {high}.")


def _read_marks(prompt: str) -> float:
    while True:
        raw = _read_text(prompt)
        try:
            value = float(raw)
        except ValueError:
            print("  Invalid input. Please enter a number (e.g. 85.5).")
            continue
        if 0.0 <= value <= MAX_MARKS:
            return value
        print(f"  Invalid input. Marks must be between 0 and {MAX_MARKS:g}.")


def render_table(students: List[Student]) -> str:
    """Render the student collection as a fixed-width text table."""
    if not students:
        return "No student records found."

    headers = ["ID", "Name", "Branch", "Year", "Marks"]
    rows = [
        [
            s.student_id,
            s.name,
            s.branch,
            str(s.year),
            f"{s.marks:.2f}",
        ]
        for s in students
    ]
    widths = [len(headers[i]) for i in range(len(headers))]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt(values: List[str]) -> str:
        return " | ".join(v.ljust(widths[i]) for i, v in enumerate(values))

    separator = "-+-".join("-" * w for w in widths)
    lines = [fmt(headers), separator]
    lines.extend(fmt(row) for row in rows)
    return "\n".join(lines)


def add_student_flow(manager: StudentManager) -> None:
    """Collect input and add a new student."""
    print("\n--- Add New Student ---")
    student_id = _read_text("Student ID: ")
    name = _read_text("Name: ")
    branch = _read_text("Branch (e.g. CSE, ECE, ME): ")
    year = _read_int("Year (1-5): ", 1, 5)
    marks = _read_marks("Marks (0-100): ")
    try:
        student = Student.create(student_id, name, branch, year, marks)
        manager.add_student(student)
        print(f"  Student '{student.name}' (ID {student.student_id}) added successfully.")
    except ValidationError as exc:
        print(f"  Error: {exc}")
    except DuplicateStudentError as exc:
        print(f"  Error: {exc}")


def view_students_flow(manager: StudentManager) -> None:
    """Display all students in a table."""
    print("\n--- All Student Records ---")
    print(render_table(manager.all_students()))


def search_students_flow(manager: StudentManager) -> None:
    """Search students by name or ID."""
    print("\n--- Search Student ---")
    term = _read_text("Search by ID or Name: ")
    results = manager.search(term)
    if not results:
        print("  No matching students found.")
        return
    print(render_table(results))


def _choose_student(manager: StudentManager, prompt: str) -> Optional[Student]:
    while True:
        student_id = _read_text(prompt)
        if not student_id:
            print("  Operation cancelled.")
            return None
        student = manager.get_by_id(student_id)
        if student is not None:
            return student
        print(f"  Error: No student found with ID '{student_id}'. Try again.")


def update_student_flow(manager: StudentManager) -> None:
    """Update editable fields of an existing student."""
    print("\n--- Update Student ---")
    student = _choose_student(manager, "Student ID to update: ")
    if student is None:
        return
    print(f"  Editing: {student}")

    fields: dict = {}
    new_name = _read_text(f"Name [{student.name}] (Enter to keep): ")
    if new_name:
        fields["name"] = new_name
    new_branch = _read_text(f"Branch [{student.branch}] (Enter to keep): ")
    if new_branch:
        fields["branch"] = new_branch
    new_year = _read_text(f"Year [{student.year}] (Enter to keep): ")
    if new_year:
        try:
            fields["year"] = int(new_year)
        except ValueError:
            print("  Invalid year. Keeping current value.")
    new_marks = _read_text(f"Marks [{student.marks:.2f}] (Enter to keep): ")
    if new_marks:
        try:
            fields["marks"] = float(new_marks)
        except ValueError:
            print("  Invalid marks. Keeping current value.")

    if not fields:
        print("  No changes made.")
        return
    try:
        updated = manager.update_student(student.student_id, **fields)
        print(f"  Student '{updated.name}' (ID {updated.student_id}) updated successfully.")
    except (ValidationError, ValueError) as exc:
        print(f"  Error: {exc}")


def delete_student_flow(manager: StudentManager) -> None:
    """Delete an existing student after confirmation."""
    print("\n--- Delete Student ---")
    student = _choose_student(manager, "Student ID to delete: ")
    if student is None:
        return
    confirm = _read_text(f"Delete '{student.name}' (ID {student.student_id})? (y/N): ")
    if confirm.lower() != "y":
        print("  Delete cancelled.")
        return
    try:
        manager.delete_student(student.student_id)
        print(f"  Student '{student.student_id}' deleted successfully.")
    except StudentNotFoundError as exc:
        print(f"  Error: {exc}")


def statistics_flow(manager: StudentManager) -> None:
    """Display summary statistics with a simple bar chart."""
    print("\n--- Statistics ---")
    stats = manager.summarize()
    if stats["total"] == 0:
        print("  No student records to summarize.")
        return
    print(f"  Total students : {stats['total']}")
    print(f"  Average marks  : {stats['average']:.2f}")
    print(f"  Highest marks  : {stats['max_marks']:.2f}")
    print(f"  Lowest marks   : {stats['min_marks']:.2f}")
    print("  Students per branch:")
    for branch, count in stats["branches"].items():
        print(f"    {branch:<10} {count:>3}  {'#' * count}")


def print_menu() -> None:
    """Display the main menu."""
    print()
    print("=" * 56)
    print("      STUDENT RECORD MANAGEMENT SYSTEM")
    print("=" * 56)
    print("  1. Add Student")
    print("  2. View All Students")
    print("  3. Search Student")
    print("  4. Update Student")
    print("  5. Delete Student")
    print("  6. Statistics")
    print("  7. Exit")
    print("=" * 56)


def run(manager: StudentManager, ask: Callable[[str], str] = input) -> None:
    """Run the interactive menu loop.

    Args:
        manager: the StudentManager to operate on.
        ask: input callable (injectable for tests).
    """
    global _ask
    _ask = ask

    actions = {
        "1": add_student_flow,
        "2": view_students_flow,
        "3": search_students_flow,
        "4": update_student_flow,
        "5": delete_student_flow,
        "6": statistics_flow,
    }
    while True:
        print_menu()
        try:
            choice = _ask("Enter your choice (1-7): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if choice == "7":
            print("Thank you for using Student Record Management System!")
            break
        if choice not in actions:
            print("  Invalid choice. Please enter a number between 1 and 7.")
            continue
        try:
            actions[choice](manager)
        except StorageError as exc:
            print(f"  Storage error: {exc}")
