<div align="center">

# Student Record Management Console App

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Tests](https://img.shields.io/badge/Tests-44%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

**A menu-driven Python console application for managing student records using OOP and
JSON file persistence — Assignment 1 of the AI/ML Internship.**

[GitHub Repository](https://github.com/shubhu-io/student-record-management)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Features](#features)
- [Technologies](#technologies)
- [Dataset](#dataset)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [Example Usage](#example-usage)
- [Screenshots](#screenshots)
- [How to Run Tests](#how-to-run-tests)
- [Results](#results)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Author](#author)
- [Assignment Requirement Coverage](#assignment-requirement-coverage)

## Overview

A fully functional **CRUD** (Create, Read, Update, Delete) console application that lets a
user add, view, search, update and delete student records. Records are saved to a JSON
file so data survives program restarts, and the app follows clean object-oriented design
(`Student`, `StudentManager`, `JsonStorage`).

## Problem Statement

Build a menu-driven Python application that lets a user add, view, search, update, and
delete student records. Each record stores a Student ID, Name, Branch, Year, and Marks.
Records are persisted to a JSON file so data survives restarts, and are displayed in a
tabular format.

## Features

- Menu-driven console interface: add, view, search, update, delete, statistics, exit
- Student records: Student ID, Name, Branch, Year, Marks
- Object-oriented design (`Student` and `StudentManager` classes)
- Persistent storage in a JSON file with atomic writes
- Tabular display of all records
- Statistics view: total students, average / highest / lowest marks, per-branch counts
- Input validation:
  - Duplicate Student IDs rejected
  - Marks validated to 0–100, Year to 1–5
  - Empty Name / Branch / ID rejected
  - Non-numeric input re-prompted gracefully
- Error handling for corrupt/missing storage files (corrupt files backed up)
- Search by ID or Name (case-insensitive substring)

## Technologies

- Python 3.9+ (standard library only, no third-party dependencies)
- JSON for persistent storage

## Dataset

Not applicable — records are entered by the user and stored in `data/students.json`,
created automatically on first save.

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
cd projects/01-student-record-management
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
  6. Statistics
  7. Exit
========================================================
Enter your choice (1-7): 1

--- Add New Student ---
Student ID: S001
Name: Alice
Branch (e.g. CSE, ECE, ME): CSE
Year (1-5): 2
Marks (0-100): 87.5
  Student 'Alice' (ID S001) added successfully.
```

Tabular output for `View All Students`:

```
--- All Student Records ---
ID   | Name  | Branch | Year | Marks
-----+-------+--------+------+-------
S001 | Alice | CSE    | 2    | 87.50
S002 | Bob   | ECE    | 1    | 99.00
```

## Screenshots

**Input** — the interactive menu and the "Add New Student" flow (prompts + typed values):

![CLI input — add student flow](docs/screenshots/app_input.png)

**Output** — the student table and the statistics report:

![CLI output — table and statistics](docs/screenshots/app_output.png)

> Images are rendered from a real program session (Chrome/Playwright not applicable — this
> is a console app; the transcript is captured live and styled like a terminal).

## How to Run Tests

```bash
python -m pytest tests/ -v
```

## Results

- **44 unit and integration tests pass** (validation, CRUD, persistence, error handling,
  statistics).
- CRUD operations, duplicate-ID detection, validation and JSON persistence verified.
- Data persists correctly across restarts (verified by storage tests).

## Limitations

- Single-user console application (no concurrency).
- Marks assume a single percentage score (0–100 as specified).
- No authentication or role-based access.

## Future Improvements

- Add sorting/filtering by branch, year or marks
- Support multiple subject marks and GPA calculation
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
