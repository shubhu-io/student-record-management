from src.manager import StudentManager
from src.storage import JsonStorage
from src.student import Student
from src import ui


def make_manager(tmp_path):
    storage = JsonStorage(str(tmp_path / "students.json"))
    return StudentManager(storage)


def run_with_inputs(manager, inputs):
    """Feed a list of inputs to the menu loop until it exits."""
    queue = list(inputs)

    def ask(prompt):
        return queue.pop(0) if queue else "7"

    ui.run(manager, ask=ask)


def test_full_crud_workflow(tmp_path, capsys):
    manager = make_manager(tmp_path)
    run_with_inputs(
        manager,
        [
            "1",           # add
            "S001",
            "Alice",
            "CSE",
            "2",
            "87.5",
            "2",           # view
            "4",           # update
            "S001",
            "",            # keep name
            "ECE",         # new branch
            "",            # keep year
            "95",
            "2",           # view
            "3",           # search
            "ali",
            "5",           # delete
            "S001",
            "y",
            "2",           # view (empty)
            "7",           # exit
        ],
    )
    out = capsys.readouterr().out
    assert "added successfully" in out
    assert "ECE" in out
    assert "deleted successfully" in out
    assert "No student records found." in out


def test_invalid_choice_and_invalid_numbers(tmp_path, capsys):
    manager = make_manager(tmp_path)
    run_with_inputs(
        manager,
        [
            "9",           # invalid menu choice
            "1",           # add
            "S001",
            "Alice",
            "CSE",
            "abc",         # invalid year -> reprompt
            "2",
            "150",         # invalid marks -> reprompt
            "50",
            "7",
        ],
    )
    out = capsys.readouterr().out
    assert "Invalid choice" in out
    assert "Invalid input" in out


def test_statistics_flow(tmp_path, capsys):
    manager = make_manager(tmp_path)
    run_with_inputs(
        manager,
        [
            "1",           # add
            "S001", "Alice", "CSE", "2", "80.0",
            "1",           # add
            "S002", "Bob", "ECE", "1", "90.0",
            "1",           # add
            "S003", "Carol", "CSE", "3", "70.0",
            "6",           # statistics
            "7",           # exit
        ],
    )
    out = capsys.readouterr().out
    assert "Total students : 3" in out
    assert "Average marks  : 80.00" in out
    assert "Highest marks  : 90.00" in out
    assert "Lowest marks   : 70.00" in out
    assert "CSE" in out and "ECE" in out


def test_statistics_flow_empty(tmp_path, capsys):
    manager = make_manager(tmp_path)
    run_with_inputs(manager, ["6", "7"])
    out = capsys.readouterr().out
    assert "No student records to summarize." in out


def test_duplicate_id_message(tmp_path, capsys):
    manager = make_manager(tmp_path)
    manager.add_student(Student.create("S001", "Alice", "CSE", 2, 80.0))
    run_with_inputs(
        manager,
        ["1", "S001", "Bob", "ECE", "3", "70", "6"],
    )
    out = capsys.readouterr().out
    assert "already exists" in out


def test_missing_student_update_message(tmp_path, capsys):
    manager = make_manager(tmp_path)
    run_with_inputs(
        manager,
        ["4", "ZZZ", "", "6"],  # unknown ID -> message, then cancel, then exit
    )
    out = capsys.readouterr().out
    assert "No student found" in out


def test_render_table_empty():
    assert ui.render_table([]) == "No student records found."


def test_render_table_content():
    students = [
        Student.create("S001", "Alice", "CSE", 2, 87.5),
        Student.create("S002", "Bob", "ECE", 1, 99.0),
    ]
    table = ui.render_table(students)
    assert "ID" in table and "Name" in table and "Marks" in table
    assert "S001" in table and "Alice" in table
