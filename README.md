# Student Record Management Console App

## Objective

Design and develop a Python console-based application that allows users to manage student
records efficiently using OOP concepts and file handling.

## Problem Statement

Build a menu-driven Python application that lets a user add, view, search, update, and
delete student records. Each record stores a Student ID, Name, Branch, Year, and Marks.
Records are persisted to a JSON file so data survives restarts. Records are displayed in a
tabular format.

## Features

- Menu-driven console interface with options to add, view, search, update, delete, and exit
- Student records with: Student ID, Name, Branch, Year, Marks
- Object-oriented design with a `Student` class and a `StudentManager` class
- Persistent storage using a JSON file (atomic writes)
- Tabular display of all records
- Input validation:
  - Duplicate Student IDs rejected
  - Marks validated to the range 0-100
  - Year validated to the range 1-5
  - Empty Name/Branch/ID rejected
  - Non-numeric input handled gracefully with re-prompting
- Error handling for corrupt/missing storage files (corrupt files are backed up)
- Search by ID or Name (case-insensitive substring)

## Technologies

- Python 3.9+ (no third-party dependencies required)
- JSON for persistent storage
- Standard library only

## Dataset

Not applicable — the application manages user-entered records. Data is stored in
`data/students.json`, which is created automatically on first save.

## Dataset Source

Not applicable.

## Project Structure

```
01-student-record-management/
├── main.py                 # Convenience entry point: python main.py
├── src/
│   ├── __init__.py
│   ├── student.py          # Student model + validation
│   ├── storage.py          # JsonStorage persistence layer
│   ├── manager.py          # StudentManager CRUD logic
│   ├── ui.py               # Console menu + input handling
│   └── main.py             # Application entry point
├── tests/
│   ├── test_student.py     # Student validation tests
│   ├── test_manager.py     # CRUD + persistence tests
│   ├── test_storage.py     # Storage error-handling tests
│   └── test_ui.py          # End-to-end menu workflow tests
├── data/                   # Created at runtime (students.json)
├── requirements.txt
└── .gitignore
```

## Installation

```bash
cd 01-student-record-management
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt   # no external dependencies
```

## How to Run

```bash
python main.py
```

or

```bash
python -m src.main
```

## Example Usage

```
Welcome to the Student Record Management System!
Records are stored in: data/students.json

========================================================
      STUDENT RECORD MANAGEMENT SYSTEM
========================================================
  1. Add Student
  2. View All Students
  3. Search Student
  4. Update Student
  5. Delete Student
  6. Exit
========================================================
Enter your choice (1-6): 1

--- Add New Student ---
Student ID: S001
Name: Alice
Branch (e.g. CSE, ECE, ME): CSE
Year (1-5): 2
Marks (0-100): 87.5
  Student 'Alice' (ID S001) added successfully.
```

Sample tabular output for `View All Students`:

```
--- All Student Records ---
ID   | Name  | Branch | Year | Marks
-----+-------+--------+------+-------
S001 | Alice | CSE    | 2    | 87.50
S002 | Bob   | ECE    | 1    | 99.00
```

## How to Run Tests

```bash
python -m pytest tests/ -v
```

## Results

- All unit and integration tests pass (see `How to Run Tests`).
- CRUD operations, duplicate-ID detection, validation, and JSON persistence verified.

## Limitations

- Single-user console application (no concurrency).
- Marks assume a single percentage-based score; the assignment did not specify a grading
  scheme, so 0-100 is used.
- No authentication or role-based access.

## Future Improvements

- Add sorting/filtering by branch, year, or marks
- Add support for multiple subject marks and GPA calculation
- Add CSV export/import
- Add a GUI or web front-end

## Author

Submitted as part of the AI/ML Internship assignments (NDVTechsys).

## Assignment Requirement Coverage

| Requirement | Implementation |
| --- | --- |
| Menu-driven program | `src/ui.py` |
| Add, view, update, delete records | `src/manager.py` (`StudentManager`) |
| Fields: Student ID, Name, Branch, Year, Marks | `src/student.py` (`Student`) |
| OOP: Student and Manager classes | `src/student.py`, `src/manager.py` |
| Text/JSON file storage | `src/storage.py` (`JsonStorage`) |
| Tabular display | `src/ui.py` (`render_table`) |
