# Explanation — Student Record Management Console App

## What this is
A menu-driven Python console application (Assignment 1) that manages student records with
full **CRUD** (Create, Read, Update, Delete) operations, built with OOP and file handling.

## What it does
- Add a student (Student ID, Name, Branch, Year, Marks)
- View all records in a table
- Search by student ID or name
- Update or delete a record
- Saves everything to `data/students.json`, so records survive restarts
- Validates input (rejects duplicate IDs, marks outside 0–100, year outside 1–5)

## Structure
- `main.py` — entry point: `python main.py`
- `src/student.py` — `Student` class (a single record)
- `src/manager.py` — `StudentManager` (add / search / update / delete logic)
- `src/storage.py` — JSON file persistence (atomic writes)
- `tests/` — 42 unit tests

## How to run
```bash
cd projects/01-student-record-management
python main.py
```

## Key result
A working, validated CRUD app whose data persists between runs — the OOP + file-handling
foundation for the whole internship.
