# Explanation — Student Record Management Console App (Assignment 1)

This document explains **every line of code** in this project, in plain English.
Read it top-to-bottom alongside each source file. No prior Python knowledge is assumed —
we start from zero and build up.

---

## Table of contents

1. [Project overview](#1-project-overview)
2. [Concepts you need first](#2-concepts-you-need-first)
3. [`main.py` — the convenience entry point](#3-mainpy--the-convenience-entry-point)
4. [`src/__init__.py` — marks the package](#4-src__init__py--marks-the-package)
5. [`src/student.py` — the `Student` model](#5-srcstudentpy--the-student-model)
6. [`src/storage.py` — JSON persistence](#6-srcstoragepy--json-persistence)
7. [`src/manager.py` — the `StudentManager`](#7-srcmanagerpy--the-studentmanager)
8. [`src/ui.py` — the console interface](#8-srcuipy--the-console-interface)
9. [`src/main.py` — the real entry point](#9-srcmainpy--the-real-entry-point)
10. [`tests/test_student.py` — validation tests](#10-teststest_studentpy--validation-tests)
11. [`tests/test_storage.py` — storage tests](#11-teststest_storagepy--storage-tests)
12. [`tests/test_manager.py` — CRUD tests](#12-teststest_managerpy--crud-tests)
13. [`tests/test_ui.py` — end-to-end menu tests](#13-teststest_uipy--end-to-end-menu-tests)
14. [Data flow end-to-end](#14-data-flow-end-to-end)
15. [How to run everything](#15-how-to-run-everything)

---

## 1. Project overview

This is a **menu-driven console application** that lets a user manage student records:
add, view, search, update and delete. Each record stores five fields:

- **Student ID** (e.g. `S001`)
- **Name**
- **Branch** (e.g. CSE, ECE, ME)
- **Year** (1–5)
- **Marks** (0–100)

The application is built with **object-oriented programming (OOP)** and follows a clean
separation of responsibilities:

| Responsibility | Class / File |
|---|---|
| What a student *is* + validation rules | `Student` in `src/student.py` |
| How records are saved/loaded | `JsonStorage` in `src/storage.py` |
| Business logic (add/update/delete/search) | `StudentManager` in `src/manager.py` |
| The text menus and input handling | functions in `src/ui.py` |
| Wiring everything together | `src/main.py` and `main.py` |

Records are saved to a JSON file (`data/students.json`), so data **survives restarts**.
The whole thing is covered by **42 automated tests** in `tests/`.

---

## 2. Concepts you need first

### Console / CLI
A *console application* runs in the terminal and communicates with text: it prints
questions and reads what you type. `input()` reads a line of text, `print()` writes text.

### CRUD
The four fundamental data operations every record-keeping app supports:
- **C**reate (add) a record
- **R**ead (view/search) records
- **U**pdate (edit) a record
- **D**elete (remove) a record

### Object-Oriented Programming (OOP)
We bundle *data* and the *functions that act on that data* into a **class**.
A class is a blueprint; an **object** (or *instance*) is a concrete copy made from it.

```python
class Dog:
    def __init__(self, name):      # runs when you create an object
        self.name = name           # "self" is the object itself
    def bark(self):                # a method = function attached to the class
        print(f"{self.name} says woof!")
```

`dog = Dog("Rex")` creates an object; `dog.bark()` calls its method.

### `@dataclass`
A decorator that automatically writes boilerplate for a data-holding class. When you write:

```python
@dataclass
class Student:
    student_id: str
    year: int
```

Python automatically gives you an `__init__` that stores `student_id` and `year`, a
nice `__repr__`, and equality comparisons — without you writing them by hand.

### Methods and special methods
- **Instance method** — receives `self`, the object it belongs to.
- **`@classmethod`** — receives `cls` (the *class*), not an instance. Used to build objects
  in alternative ways, e.g. `Student.from_dict(data)`.
- **`__post_init__`** — dataclasses run this *after* the automatically generated
  `__init__`. It's the perfect place to validate values.
- **`__str__`** — defines what `print(obj)` shows.

### Properties (`@property`)
A method that looks like an attribute. `manager.count` is actually
`len(self._students)` — the underscore prefix (`_students`) marks it "private" (an
internal detail you shouldn't touch directly).

### Exceptions
When something goes wrong, Python *raises* an exception (an error object). You can
*catch* it with `try`/`except`. Custom exceptions like `ValidationError` let different
layers of the app signal specific problems.

### Type hints
`def load(self) -> List[Dict]:` — the `-> List[Dict]` part is a **type hint**. It tells
readers (and tools) what the function returns. Python ignores it at runtime; it's
documentation that tools can check.

### Modules and packages
- A **module** is one `.py` file.
- A **package** is a folder containing an `__init__.py`; its modules can be imported as
  `from src.student import Student`.
- **Relative imports** use dots: `from .student import Student` means "from the
  `student` module **in the same package** as this file".

### `sys.path` and running scripts
When Python starts, it only looks for modules in certain folders (`sys.path`). If you run
`python main.py`, Python adds `main.py`'s folder to `sys.path`, so `import src...` works.
We sometimes need to *manually* insert a folder so imports resolve correctly (see §3).

### `if __name__ == "__main__":`
`__name__` is a magic variable. When a file is run directly (`python file.py`), its
`__name__` is `"__main__"`. When it is *imported*, `__name__` is the module's name. This
guard makes the code inside run **only** when the file is executed directly — importing
it won't trigger side effects.

### JSON
**JSON** (JavaScript Object Notation) is a text format for storing structured data:

```json
[
  {"student_id": "S001", "name": "Alice", "year": 2}
]
```

Python's `json` module turns Python objects into JSON text (`json.dump`) and back
(`json.load`). JSON is human-readable and easy to edit.

### Atomic writes
If a program crashes mid-write, a file can be left **half-written** (corrupt). The
*atomic* trick is: write to a temporary file first, then `os.replace` it over the real
file. `os.replace` swaps files in one step, so the destination is always either the old
complete file or the new complete file — never a half-written one.

### `.strip()`
Removes whitespace (spaces, tabs, newlines) from both ends of a string.
`"  Alice  ".strip()` → `"Alice"`. This stops users accidentally saving `" S001 "`.

### String formatting
- **f-string**: `f"ID {sid}"` inserts the value of `sid`.
- `:g` formats a float without trailing zeros (`100.0` → `100`).
- `:.2f` formats with two decimals (`87.5` → `87.50`).
- `.ljust(n)` pads a string on the right with spaces up to width `n`, which aligns text
  into table columns.

### Pytest
The `tests/` folder uses **pytest**:
- `assert X` passes if `X` is truthy, otherwise the test fails.
- `with pytest.raises(SomeError):` asserts that an error *is* raised inside the block.
- `@pytest.fixture` creates reusable setup; tests receive fixtures as arguments.
- `tmp_path` is a built-in fixture giving each test a private temp folder.
- `@pytest.mark.parametrize("x", [1, 2])` runs the same test once per value.
- `capsys` captures what the program printed, so tests can check output text.

### Dependency injection
Instead of hard-coding `input` inside the menu, the code passes the "ask the user"
function in as an argument. Tests can then inject a fake function that returns a canned
list of answers, so the whole app can be tested without a human typing.

---

## 3. `main.py` — the convenience entry point

This is the file you run with `python main.py`. It does almost no work itself — it just
makes sure the `src` package is importable, then hands control to the real entry point.

```python
1  """Convenience entry point: python main.py"""
```

- **Line 1** — a *docstring* (triple-quoted string) describing the file. It's not code.

```python
3  import sys
4  import os
```

- **Line 3** — `import sys` gives access to Python's runtime information, including
  `sys.path`, the list of folders Python searches for modules.
- **Line 4** — `import os` gives operating-system helpers for working with paths.

```python
6  sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
```

- **Line 6** — this makes our package importable no matter *where* the script is run from:
  - `__file__` is this file's path (e.g. `.../01-student-record-management/main.py`).
  - `os.path.abspath(__file__)` makes it an absolute path (removes `..` / relative bits).
  - `os.path.dirname(...)` returns the *folder* containing the file — the project root.
  - `sys.path.insert(0, ...)` puts that folder at the **front** of the module search
    path, so `import src...` can find the `src` package.

```python
8  from src.main import main  # noqa: E402
```

- **Line 8** — imports the `main` function from `src/main.py`.
  - `# noqa: E402` is a note to *linters* (style checkers) saying "yes, I know this
    import isn't at the top of the file — that's intentional", because we *need* the
    `sys.path` line above it to run first.

```python
10 if __name__ == "__main__":
11     main()
```

- **Lines 10–11** — the standard guard from §2: run `main()` only when this file is
  executed directly, not when it is imported.

---

## 4. `src/__init__.py` — marks the package

```python
1  """Student Record Management package."""
3  __version__ = "1.0.0"
```

- **Line 1** — docstring for the package.
- **Line 3** — sets a package version. It also has a second, crucial role: its mere
  presence tells Python that `src/` is a **package** that can be imported as `import src`
  or `from src import ...`.

---

## 5. `src/student.py` — the `Student` model

This file defines what a student record is and enforces the validation rules.

### 5.1 Imports and constants (lines 1–9)

```python
3  from dataclasses import dataclass, asdict
4  from typing import Dict
```

- **Line 3** — `dataclass` is the decorator that auto-generates `__init__` etc.
  `asdict` converts a dataclass object into a plain dictionary (useful for JSON).
- **Line 4** — `Dict` is a type hint meaning "a dictionary".

```python
6  MIN_MARKS = 0.0
7  MAX_MARKS = 100.0
8  MIN_YEAR = 1
9  MAX_YEAR = 5
```

- **Lines 6–9** — the validation boundaries as named constants. Using named constants
  instead of "magic numbers" makes the code self-documenting and easy to change in one
  place. Marks are a percentage (0–100); a student's year of study is 1–5.

### 5.2 The `ValidationError` exception (lines 12–14)

```python
12 class ValidationError(ValueError):
13     """Raised when a student record fails validation."""
```

- A custom error type. It *inherits* from the built-in `ValueError`, so anywhere that
  already catches `ValueError` will also catch this. Raising it signals "the record is
  not valid and here's why".

### 5.3 The `Student` dataclass and its fields (lines 16–28)

```python
16 @dataclass
17 class Student:
21     student_id: str
22     name: str
23     branch: str
24     year: int
25     marks: float
```

- **Line 16** — `@dataclass` auto-creates `__init__`, `__repr__`, and `==`.
- **Lines 21–25** — the five fields required by the assignment, each with a type hint:
  two strings, one integer, one float.

### 5.4 `__post_init__` — validation (lines 30–65)

```python
30     def __post_init__(self) -> None:
31         """Validate field values after construction."""
32         student_id = str(self.student_id).strip()
33         name = str(self.name).strip()
34         branch = str(self.branch).strip()
```

- **Lines 32–34** — for each text field: `str(...)` converts whatever was passed into a
  string (so a number like `123` becomes `"123"`), then `.strip()` removes surrounding
  whitespace. We keep these cleaned versions in local variables for now.

```python
36         if not student_id:
37             raise ValidationError("Student ID cannot be empty.")
38         if not name:
39             raise ValidationError("Name cannot be empty.")
40         if not branch:
41             raise ValidationError("Branch cannot be empty.")
```

- **Lines 36–41** — an empty string is "falsy", so `if not student_id` means "if it's
  empty". If any required text field is empty, we raise `ValidationError` with a clear
  message. This *stops construction* — no invalid student can ever exist.

```python
43         try:
44             year = int(self.year)
45         except (TypeError, ValueError) as exc:
46             raise ValidationError("Year must be a whole number.") from exc
47         if year < MIN_YEAR or year > MAX_YEAR:
48             raise ValidationError(
49                 f"Year must be between {MIN_YEAR} and {MAX_YEAR}."
50             )
```

- **Line 44** — `int(self.year)` tries to convert year to an integer. This also catches
  string inputs like `"2"`.
- **Line 45** — if the value can't be converted (e.g. `"abc"`, `None`), Python raises
  `TypeError`/`ValueError`; we catch it and re-raise as `ValidationError` with a friendly
  message. `from exc` chains the original error so debugging is easier.
- **Lines 47–50** — range check: reject years below 1 or above 5, again with an
  f-string message that shows the actual boundary values.

```python
52         try:
53             marks = float(self.marks)
54         except (TypeError, ValueError) as exc:
55             raise ValidationError("Marks must be a number.") from exc
56         if marks < MIN_MARKS or marks > MAX_MARKS:
57             raise ValidationError(
58                 f"Marks must be between {MIN_MARKS} and {MAX_MARKS}."
59             )
```

- **Lines 52–59** — the same pattern for marks: convert to `float` (so `"87.5"` works),
  catch conversion errors, then range-check against 0–100.

```python
61         self.student_id = student_id
62         self.name = name
63         self.branch = branch
64         self.year = year
65         self.marks = marks
```

- **Lines 61–65** — only *after* every check passes do we write the cleaned values back
  onto the object. This guarantees that a `Student` object is always valid — invalid
  input never makes it into the object's attributes.

### 5.5 `to_dict` — serialisation (lines 67–69)

```python
67     def to_dict(self) -> Dict:
68         """Serialize to a JSON-compatible dictionary."""
69         return asdict(self)
```

- `asdict(self)` turns the dataclass into a plain dict:
  `{"student_id": "S001", "name": "Alice", ...}`. This dict can be handed straight to
  `json.dump`. (A dataclass object itself cannot be JSON-serialised, but a dict can.)

### 5.6 `create` — a classmethod factory (lines 71–87)

```python
71     @classmethod
72     def create(
73         cls,
74         student_id: str,
75         name: str,
76         branch: str,
77         year: int,
78         marks: float,
79     ) -> "Student":
80         """Explicit factory method (validation runs via __post_init__)."""
81         return cls(
82             student_id=student_id,
83             name=name,
84             branch=branch,
85             year=year,
86             marks=marks,
87         )
```

- A **factory method** — a conventional, named way to construct a `Student`. It simply
  calls `cls(...)`, which triggers the dataclass `__init__`, which triggers
  `__post_init__`, which runs validation. Returning `cls(...)` is the same as calling
  `Student(...)` (there's no return-type annotation visible in the signature to keep it
  simple). The "..." in `-> "Student"` is a quoted *forward reference* (fine with modern
  Python).

### 5.7 `from_dict` — deserialisation (lines 89–100)

```python
89     @classmethod
90     def from_dict(cls, data: Dict) -> "Student":
91         """Deserialize from a dictionary."""
92         if not isinstance(data, dict):
93             raise ValidationError("Student record must be a dictionary.")
94         return cls(
95             student_id=data.get("student_id"),
96             name=data.get("name"),
97             branch=data.get("branch"),
98             year=data.get("year"),
99             marks=data.get("marks"),
100         )
```

- **Line 92** — defensive check: if what we loaded from storage isn't actually a dict
  (e.g. a string or a number), fail fast with a clear message.
- **Lines 94–100** — `data.get("key")` returns the value for that key, or `None` if it's
  missing. A missing field means `year=None` / `marks=None`, which `__post_init__` will
  then reject with `ValidationError`. So corrupt storage records get filtered out (see
  `manager.load`, §7).

### 5.8 `__str__` — human-friendly printing (lines 102–106)

```python
102     def __str__(self) -> str:
103         return (
104             f"{self.student_id} | {self.name} | {self.branch} "
105             f"| Year {self.year} | {self.marks:.2f}"
106         )
```

- Defines what `print(student)` displays — a readable one-line summary:
  `S001 | Alice | CSE | Year 2 | 87.50`. `:.2f` forces two decimal places for marks.

---

## 6. `src/storage.py` — JSON persistence

This file owns *all* disk access. Nothing else in the app reads or writes files.

### 6.1 Imports and `StorageError` (lines 1–9)

```python
3  import json
4  import os
5  from typing import List, Dict
```

- `json` — read/write JSON. `os` — path handling and atomic file replacement.
  `List`, `Dict` — type hints.

```python
8  class StorageError(Exception):
9      """Raised when the storage file cannot be read or written."""
```

- Custom error for storage problems (corrupt file, write failure). `ui.py` catches this
  to show a friendly message instead of a crash.

### 6.2 `__init__` (lines 15–16)

```python
15     def __init__(self, file_path: str) -> None:
16         self.file_path = file_path
```

- Stores the path to the JSON file this storage object manages.

### 6.3 `load` — read records (lines 18–45)

```python
24         if not os.path.exists(self.file_path):
25             return []
```

- **Lines 24–25** — if the file doesn't exist yet (first run), there are simply no
  records, so return an empty list. No error.

```python
26         try:
27             with open(self.file_path, "r", encoding="utf-8") as handle:
28                 data = json.load(handle)
```

- **Line 27** — `open(...)` opens the file. `"r"` = read mode, `encoding="utf-8"`
  declares the text encoding (important for non-ASCII names). The `with` block guarantees
  the file is closed even if an error occurs.
- **Line 28** — `json.load(handle)` parses the JSON text into a Python object (a list of
  dicts, if the file is well-formed).

```python
29         except json.JSONDecodeError:
30             backup = f"{self.file_path}.corrupt"
31             try:
32                 os.replace(self.file_path, backup)
33             except OSError:
34                 pass
35             raise StorageError(
36                 f"Storage file '{self.file_path}' was corrupted. "
37                 f"It has been backed up to '{backup}'. Start with an empty store."
38             )
```

- **Line 29** — `JSONDecodeError` means the file's text isn't valid JSON (it was
  corrupted, e.g. by a crash or manual editing). We don't want to destroy the evidence,
  so:
- **Lines 30–34** — we *rename* the bad file to `students.json.corrupt` using
  `os.replace` (works across filesystems, atomic). If even the rename fails (`OSError`),
  we swallow it (`pass`) and continue — the backup is a nice-to-have, not essential.
- **Lines 35–38** — raise `StorageError` with a message that tells the user the file was
  backed up and the app will start empty.

```python
39         except OSError as exc:
40             raise StorageError(f"Could not read '{self.file_path}': {exc}") from exc
```

- **Lines 39–40** — any other read problem (permissions, drive errors) becomes a
  `StorageError` with the underlying reason chained on.

```python
41         if not isinstance(data, list):
42             raise StorageError(
43                 f"Storage file '{self.file_path}' does not contain a list of records."
44             )
```

- **Lines 41–44** — valid JSON but the wrong shape (e.g. `{"not": "a list"}`) is also a
  problem, so we raise `StorageError`.

```python
45         return data
```

- Returns the list of record dicts.

### 6.4 `save` — atomic write (lines 47–63)

```python
49         directory = os.path.dirname(os.path.abspath(self.file_path))
50         os.makedirs(directory, exist_ok=True)
```

- **Line 49** — the folder that will contain the file (e.g. `.../data`).
- **Line 50** — `os.makedirs(directory, exist_ok=True)` creates that folder if it
  doesn't exist. `exist_ok=True` means "don't error if it already exists". This is how
  `data/` gets auto-created on first save.

```python
51         temp_path = f"{self.file_path}.tmp"
```

- The temporary file we write to first.

```python
52         try:
53             with open(temp_path, "w", encoding="utf-8") as handle:
54                 json.dump(records, handle, indent=2)
55             os.replace(temp_path, self.file_path)
```

- **Line 53** — `"w"` = write mode. Note we write to the **temp** file, not the real one.
- **Line 54** — `json.dump(records, handle, indent=2)` writes the records as pretty
  JSON (2-space indentation makes it human-readable).
- **Line 55** — `os.replace(temp_path, self.file_path)` swaps the finished temp file
  over the real file in one atomic step. Because we never write directly to the real
  file, a crash can never leave it half-written (see *atomic writes* in §2).

```python
56         except OSError as exc:
57             raise StorageError(f"Could not write '{self.file_path}': {exc}") from exc
58         finally:
59             if os.path.exists(temp_path):
60                 try:
61                     os.remove(temp_path)
62                 except OSError:
63                     pass
```

- **Lines 56–57** — write failures become `StorageError`.
- **Lines 58–63** — `finally` runs whether the write succeeded or failed. If the temp
  file still exists (e.g. the write failed halfway), remove it so we don't leave junk
  behind. `os.path.exists` checks before removing; any removal error is ignored.

---

## 7. `src/manager.py` — the `StudentManager`

This is the "brain" of the app: it keeps the in-memory list of students, applies the
business rules, and uses `JsonStorage` to persist changes.

### 7.1 Imports and error classes (lines 1–14)

```python
3  from typing import List, Optional
5  from .storage import JsonStorage, StorageError
6  from .student import Student, ValidationError
```

- **Line 3** — `Optional[Student]` means "a `Student`, or `None`".
- **Lines 5–6** — relative imports from the same package: we need `JsonStorage` and
  `StorageError` for persistence, and `Student` + `ValidationError` for record handling.

```python
9  class DuplicateStudentError(ValueError):
10     """Raised when adding a student with an existing ID."""
13 class StudentNotFoundError(KeyError):
14     """Raised when a requested student ID does not exist."""
```

- Two domain-specific errors. Note `DuplicateStudentError` inherits from `ValueError`
  and `StudentNotFoundError` from `KeyError` — the inheritance keeps them compatible with
  generic error handling.

### 7.2 `__init__` (lines 20–23)

```python
20     def __init__(self, storage: JsonStorage) -> None:
21         self._storage = storage
22         self._students: List[Student] = []
23         self.load()
```

- **Line 21** — keeps a reference to the storage layer (dependency injection — the caller
  decides which file to use, which makes testing easy).
- **Line 22** — the in-memory list starts empty. The leading underscore is a convention
  meaning "internal".
- **Line 23** — immediately calls `load()` to fill the list from disk, so a new manager
  starts with the previously saved data.

### 7.3 `load` — read from storage (lines 25–34)

```python
26         records = self._storage.load()
27         students: List[Student] = []
28         for record in records:
29             try:
30                 students.append(Student.from_dict(record))
31             except ValidationError:
32                 continue
33         self._students = students
```

- **Line 26** — get the list of dicts from storage (see §6.3).
- **Lines 28–32** — for each dict, try to build a `Student`. `from_dict` raises
  `ValidationError` for a corrupt/missing-field record; we `continue` (skip it) so one
  bad record doesn't break the whole app. This is the "graceful" part of the error
  handling.
- **Line 33** — store the valid students.

### 7.4 `save` — persist the collection (lines 36–38)

```python
36     def save(self) -> None:
37         """Persist the current collection."""
38         self._storage.save([student.to_dict() for student in self._students])
```

- A *list comprehension* builds `[student.to_dict() for student in self._students]` —
  one dict per student — and hands it to the storage layer. Every CRUD operation calls
  this after modifying the list, so the file always matches memory.

### 7.5 `count` — a property (lines 40–43)

```python
40     @property
41     def count(self) -> int:
42         """Number of students in the collection."""
43         return len(self._students)
```

- `len(self._students)` is exposed as `manager.count` — reads like an attribute, behaves
  like a method.

### 7.6 `get_by_id` (lines 45–51)

```python
45     def get_by_id(self, student_id: str) -> Optional[Student]:
46         """Return the student with the given ID or None."""
47         target = student_id.strip()
48         for student in self._students:
49             if student.student_id == student_id:
50                 return student
51         return None
```

- **Line 47** — strip whitespace from the caller's input so `" S001 "` matches `"S001"`.
- **Lines 48–51** — linear search: compare each student's ID; return the first match, or
  `None` if none match. (This is why duplicate IDs must be prevented — see `add_student`.)

### 7.7 `add_student` (lines 53–61)

```python
53     def add_student(self, student: Student) -> Student:
54         """Add a new student. Raises DuplicateStudentError on duplicate ID."""
55         if self.get_by_id(student.student_id) is not None:
56             raise DuplicateStudentError(
57                 f"A student with ID '{student.student_id}' already exists."
58             )
59         self._students.append(student)
60         self.save()
61         return student
```

- **Lines 55–58** — the uniqueness rule: if an ID already exists, refuse to add.
  `get_by_id(...) is not None` means "a student with this ID exists".
- **Line 59** — otherwise append to the list.
- **Line 60** — persist immediately (so data survives even if the user quits next).
- **Line 61** — return the added student (useful for the UI to print confirmation).

### 7.8 `update_student` (lines 63–90)

```python
63     def update_student(self, student_id: str, **fields) -> Student:
```

- `**fields` collects any number of keyword arguments into a dict, e.g.
  `update_student("S001", marks=95.0, branch="ECE")` → `fields = {"marks": 95.0,
  "branch": "ECE"}`. This lets callers change only the fields they want.

```python
68         student = self.get_by_id(student_id)
69         if student is None:
70             raise StudentNotFoundError(f"No student with ID '{student_id}'.")
```

- **Lines 68–70** — the record must exist first.

```python
72         editable = {"name", "branch", "year", "marks"}
73         unknown = set(fields) - editable
74         if unknown:
75             raise ValueError(f"Unknown fields: {sorted(unknown)}")
```

- **Lines 72–75** — whitelist the editable fields. `student_id` is deliberately **not**
  included (IDs are immutable). `set(fields) - editable` gives any keys we don't allow;
  if there are any, raise `ValueError`. This stops accidental typos from silently being
  ignored.

```python
77         # Build candidate values and validate through Student.create.
78         candidate = {
79             "student_id": student.student_id,
80             "name": fields.get("name", student.name),
81             "branch": fields.get("branch", student.branch),
82             "year": fields.get("year", student.year),
83             "marks": fields.get("marks", student.marks),
84         }
85         updated = Student.create(**candidate)
```

- **Lines 78–84** — build a full candidate record: keep the original ID, and for each
  field use the *new* value if provided, else keep the old one
  (`fields.get("name", student.name)` returns `fields["name"]` if present, otherwise
  `student.name`).
- **Line 85** — `Student.create(**candidate)` spreads the dict into keyword arguments
  and constructs a new `Student`. Crucially, this **re-runs all validation** — so
  `marks=150` gets rejected here with `ValidationError`.

```python
87         index = self._students.index(student)
88         self._students[index] = updated
89         self.save()
90         return updated
```

- **Line 87** — `.index(student)` finds the position of the *old* student object in the
  list. (A Student is immutable in practice because we always replace it with a new one.)
- **Line 88** — replace the old record with the validated new one.
- **Lines 89–90** — persist and return.

### 7.9 `delete_student` (lines 92–99)

```python
92     def delete_student(self, student_id: str) -> Student:
93         """Delete the student with the given ID."""
94         student = self.get_by_id(student_id)
95         if student is None:
96             raise StudentNotFoundError(f"No student with ID '{student_id}'.")
97         self._students.remove(student)
98         self.save()
99         return student
```

- Find the student, raise if missing, `.remove(student)` deletes it from the list by
  value (equality from the dataclass makes this work), persist, and return the removed
  record (so the UI can show what was deleted).

### 7.10 `search` (lines 101–110)

```python
101     def search(self, term: str) -> List[Student]:
102         """Search students by ID or name (case-insensitive substring)."""
103         needle = term.strip().lower()
104         if not needle:
105             return []
106         return [
107             student
108             for student in self._students
109             if needle in student.student_id.lower() or needle in student.name.lower()
110         ]
```

- **Line 103** — `needle` = the search text, trimmed and lowercased.
- **Lines 104–105** — an empty search matches nothing.
- **Lines 106–110** — a *list comprehension with a condition*: keep a student if the
  needle appears anywhere inside their lowercased ID **or** lowercased name.
  `needle in string` is a substring check. Lowercasing both sides makes the search
  case-insensitive: `"ALI"` finds `"Alice"`.

### 7.11 `all_students` (lines 112–114)

```python
112     def all_students(self) -> List[Student]:
113         """Return a copy of all students."""
114         return list(self._students)
```

- `list(self._students)` builds a new list (a *shallow copy*) so callers can't mutate
  the manager's internal list by accident.

---

## 8. `src/ui.py` — the console interface

This file is responsible for everything the user sees and types. It contains no business
rules — it asks questions, passes answers to the manager, and prints results.

### 8.1 Imports, constant, and the `_ask` hook (lines 1–11)

```python
3  from typing import Callable, List, Optional
5  from .manager import StudentManager, DuplicateStudentError, StudentNotFoundError
6  from .student import Student, ValidationError
7  from .storage import StorageError
```

- **Line 3** — `Callable[[str], str]` is a type hint meaning "a function that takes one
  string and returns one string".
- **Lines 5–7** — import the manager, the errors it raises, and `StorageError`.

```python
9  MAX_MARKS = 100.0
```

- Local copy of the marks ceiling for input validation messages.

```python
11 _ask: Callable[[str], str] = input
```

- `_ask` is a module-level **variable holding a function**. It defaults to Python's
  built-in `input`, but `run()` can swap it for a fake (see §8.15). The leading
  underscore marks it as internal.

### 8.2 `_read_text` (lines 14–15)

```python
14 def _read_text(prompt: str) -> str:
15     return _ask(prompt).strip()
```

- Every "type something" helper is built on this: show the prompt, call `_ask` (i.e.
  `input` normally), and strip whitespace from the answer.

### 8.3 `_read_int` (lines 18–28)

```python
18 def _read_int(prompt: str, low: int, high: int) -> int:
19     while True:
20         raw = _read_text(prompt)
21         try:
22             value = int(raw)
23         except ValueError:
24             print(f"  Invalid input. Please enter a whole number between {low} and {high}.")
25             continue
26         if low <= value <= high:
27             return value
28         print(f"  Invalid input. Please enter a number between {low} and {high}.")
```

- An infinite `while True` loop that only exits via `return`. This is the classic
  "keep asking until the answer is valid" pattern:
  - **Line 22** — try converting the answer to `int`.
  - **Lines 23–25** — if conversion fails (e.g. `"abc"`), print a hint and `continue`
    (jump back to the top and ask again).
  - **Lines 26–27** — if the number is within `[low, high]`, return it.
  - **Line 28** — if it's a number but out of range, ask again.

### 8.4 `_read_marks` (lines 31–41)

```python
31 def _read_marks(prompt: str) -> float:
32     while True:
33         raw = _read_text(prompt)
34         try:
35             value = float(raw)
36         except ValueError:
37             print("  Invalid input. Please enter a number (e.g. 85.5).")
38             continue
39         if 0.0 <= value <= MAX_MARKS:
40             return value
41         print(f"  Invalid input. Marks must be between 0 and {MAX_MARKS:g}.")
```

- The same loop for marks, but using `float` (marks may be decimal, e.g. `87.5`).
  `{MAX_MARKS:g}` formats `100.0` as `100` in the message.

### 8.5 `render_table` (lines 44–71)

This builds the fixed-width text table shown when viewing records.

```python
44 def render_table(students: List[Student]) -> str:
45     """Render the student collection as a fixed-width text table."""
46     if not students:
47         return "No student records found."
```

- **Lines 46–47** — handle the empty case.

```python
49     headers = ["ID", "Name", "Branch", "Year", "Marks"]
50     rows = [
51         [
52             s.student_id,
53             s.name,
54             s.branch,
55             str(s.year),
56             f"{s.marks:.2f}",
57         ]
58         for s in students
59     ]
```

- **Lines 49–59** — headers define the columns. `rows` is a list of lists — one row per
  student, with every cell already converted to a string (`str(s.year)`,
  `f"{s.marks:.2f}"`).

```python
60     widths = [len(headers[i]) for i in range(len(headers))]
61     for row in rows:
62         for i, cell in enumerate(row):
63             widths[i] = max(widths[i], len(cell))
```

- **Lines 60–63** — compute each column's width: start from the header lengths, then for
  every cell grow the width if the cell is longer. `enumerate(row)` gives
  `(column_index, cell)` pairs.

```python
65     def fmt(values: List[str]) -> str:
66         return " | ".join(v.ljust(widths[i]) for i, v in enumerate(values))
```

- **Lines 65–66** — `fmt` formats one row: `v.ljust(widths[i])` pads each cell to the
  column width, and `" | ".join(...)` glues them together with ` | ` separators. The
  result is perfectly aligned columns.

```python
68     separator = "-+-".join("-" * w for w in widths)
69     lines = [fmt(headers), separator]
70     lines.extend(fmt(row) for row in rows)
71     return "\n".join(lines)
```

- **Line 68** — the header separator: for each width, a run of `-` of that length,
  joined with `-+-`. Result: `-----+-------+--------+------+-------`.
- **Lines 69–71** — stack header, separator, and body rows; join with newlines and
  return the finished table string. (The caller prints it.)

### 8.6 `add_student_flow` (lines 74–89)

```python
74 def add_student_flow(manager: StudentManager) -> None:
75     """Collect input and add a new student."""
76     print("\n--- Add New Student ---")
77     student_id = _read_text("Student ID: ")
78     name = _read_text("Name: ")
79     branch = _read_text("Branch (e.g. CSE, ECE, ME): ")
80     year = _read_int("Year (1-5): ", 1, 5)
81     marks = _read_marks("Marks (0-100): ")
```

- **Lines 77–81** — collect each field. Text fields use `_read_text`; the numeric ones
  use the validating readers, so by the time we have these values they're already valid
  *types* (year is an int in range, marks is a float in range).

```python
82     try:
83         student = Student.create(student_id, name, branch, year, marks)
84         manager.add_student(student)
85         print(f"  Student '{student.name}' (ID {student.student_id}) added successfully.")
86     except ValidationError as exc:
87         print(f"  Error: {exc}")
88     except DuplicateStudentError as exc:
89         print(f"  Error: {exc}")
```

- **Lines 82–89** — construct and add, catching the two realistic failures:
  - `ValidationError` — e.g. an empty name (the type readers can't check text emptiness,
    so `Student.create` catches it).
  - `DuplicateStudentError` — the ID is already taken.
  Both are printed as friendly `Error: ...` messages instead of crashing the program.

### 8.7 `view_students_flow` (lines 92–95)

```python
92 def view_students_flow(manager: StudentManager) -> None:
93     """Display all students in a table."""
94     print("\n--- All Student Records ---")
95     print(render_table(manager.all_students()))
```

- Prints the section header and the rendered table of every student.

### 8.8 `search_students_flow` (lines 98–106)

```python
98 def search_students_flow(manager: StudentManager) -> None:
99     """Search students by name or ID."""
100     print("\n--- Search Student ---")
101     term = _read_text("Search by ID or Name: ")
102     results = manager.search(term)
103     if not results:
104         print("  No matching students found.")
105         return
106     print(render_table(results))
```

- Ask for a term, run `manager.search`, and either report no matches or render the
  matching subset.

### 8.9 `_choose_student` (lines 109–118)

```python
109 def _choose_student(manager: StudentManager, prompt: str) -> Optional[Student]:
110     while True:
111         student_id = _read_text(prompt)
112         if not student_id:
113             print("  Operation cancelled.")
114             return None
115         student = manager.get_by_id(student_id)
116         if student is not None:
117             return student
118         print(f"  Error: No student found with ID '{student_id}'. Try again.")
```

- A shared helper for update/delete flows. Loop until the user either:
  - enters a **blank** ID → cancel (return `None`), or
  - enters an **existing** ID → return that student.
  A non-existent ID just prints an error and re-prompts.

### 8.10 `update_student_flow` (lines 121–156)

```python
121 def update_student_flow(manager: StudentManager) -> None:
122     """Update editable fields of an existing student."""
123     print("\n--- Update Student ---")
124     student = _choose_student(manager, "Student ID to update: ")
125     if student is None:
126         return
127     print(f"  Editing: {student}")
```

- **Lines 124–126** — pick the student (or bail if cancelled). **Line 127** shows the
  current record via `__str__`.

```python
129     fields: dict = {}
130     new_name = _read_text(f"Name [{student.name}] (Enter to keep): ")
131     if new_name:
132         fields["name"] = new_name
133     new_branch = _read_text(f"Branch [{student.branch}] (Enter to keep): ")
134     if new_branch:
135         fields["branch"] = new_branch
136     new_year = _read_text(f"Year [{student.year}] (Enter to keep): ")
137     if new_year:
138         try:
139             fields["year"] = int(new_year)
140         except ValueError:
141             print("  Invalid year. Keeping current value.")
142     new_marks = _read_text(f"Marks [{student.marks:.2f}] (Enter to keep): ")
143     if new_marks:
144         try:
145             fields["marks"] = float(new_marks)
146         except ValueError:
147             print("  Invalid marks. Keeping current value.")
```

- **Lines 129–147** — a "leave blank to keep" UI. The prompt shows the current value in
  brackets, e.g. `Name [Alice] (Enter to keep): `. If the user types something, it's
  added to the `fields` dict that will be passed to the manager. Year/marks are converted
  to int/float; a bad conversion just prints a warning and keeps the old value (the
  manager will do the range validation later anyway).

```python
149     if not fields:
150         print("  No changes made.")
151         return
152     try:
153         updated = manager.update_student(student.student_id, **fields)
154         print(f"  Student '{updated.name}' (ID {updated.student_id}) updated successfully.")
155     except (ValidationError, ValueError) as exc:
156         print(f"  Error: {exc}")
```

- **Lines 149–151** — if nothing was typed, nothing to do.
- **Lines 152–156** — call the manager with `**fields` (spread the dict into keyword
  arguments) and catch the errors it might raise. `ValidationError` is a subclass of
  `ValueError`, so listing both is belt-and-braces; this catches invalid new values
  (e.g. `year=9`).

### 8.11 `delete_student_flow` (lines 159–173)

```python
159 def delete_student_flow(manager: StudentManager) -> None:
160     """Delete an existing student after confirmation."""
161     print("\n--- Delete Student ---")
162     student = _choose_student(manager, "Student ID to delete: ")
163     if student is None:
164         return
165     confirm = _read_text(f"Delete '{student.name}' (ID {student.student_id})? (y/N): ")
166     if confirm.lower() != "y":
167         print("  Delete cancelled.")
168         return
169     try:
170         manager.delete_student(student.student_id)
171         print(f"  Student '{student.student_id}' deleted successfully.")
172     except StudentNotFoundError as exc:
173         print(f"  Error: {exc}")
```

- Pick the student, then **confirm** before deleting (the `(y/N)` convention means "yes
  or no, default no"). Only an exact `y` (after lowering case) proceeds. The
  `StudentNotFoundError` catch is defensive — the record could have been changed between
  choosing and deleting in exotic cases.

### 8.12 `print_menu` (lines 176–188)

```python
176 def print_menu() -> None:
177     """Display the main menu."""
178     print()
179     print("=" * 56)
180     print("      STUDENT RECORD MANAGEMENT SYSTEM")
181     print("=" * 56)
182     print("  1. Add Student")
...
187     print("=" * 56)
```

- Just prints the banner and the six numbered options. `"=" * 56` repeats the `=`
  character 56 times to draw a line.

### 8.13 `run` — the main loop (lines 191–224)

```python
191 def run(manager: StudentManager, ask: Callable[[str], str] = input) -> None:
198     global _ask
199     _ask = ask
```

- **Line 191** — the entry point of the UI. The second parameter `ask` defaults to the
  real `input`; tests pass a fake. `-> None` means it returns nothing.
- **Lines 198–199** — `global _ask` tells Python "I'm assigning to the *module-level*
  `_ask`, not creating a local one". We then point it at the injected function, so every
  `_read_text` call uses the injected version.

```python
201     actions = {
202         "1": add_student_flow,
203         "2": view_students_flow,
204         "3": search_students_flow,
205         "4": update_student_flow,
206         "5": delete_student_flow,
207     }
```

- **Lines 201–207** — a **dispatch table**: maps the menu number (a string, since input
  returns strings) to the function that handles it. Functions are *first-class* in
  Python, so they can be stored in a dict and called later.

```python
208     while True:
209         print_menu()
210         try:
211             choice = _ask("Enter your choice (1-6): ").strip()
212         except (EOFError, KeyboardInterrupt):
213             print("\nGoodbye!")
214             break
```

- **Line 208** — the infinite main loop.
- **Lines 210–214** — read the choice. `KeyboardInterrupt` (Ctrl+C) and `EOFError`
  (Ctrl+Z/Ctrl+D — no more input) both gracefully end the app instead of crashing.

```python
215         if choice == "6":
216             print("Thank you for using Student Record Management System!")
217             break
```

- **Lines 215–217** — exit option.

```python
218         if choice not in actions:
219             print("  Invalid choice. Please enter a number between 1 and 6.")
220             continue
```

- **Lines 218–220** — anything not in the dispatch table (e.g. `"9"`, `"hello"`) gets a
  message and loops again.

```python
221         try:
222             actions[choice](manager)
223         except StorageError as exc:
224             print(f"  Storage error: {exc}")
```

- **Lines 221–224** — call the chosen handler with the manager. If any handler
  encounters a storage problem, we catch `StorageError` here at the top level and show a
  friendly message rather than crashing the loop — the user can keep using the app.

---

## 9. `src/main.py` — the real entry point

This file wires the pieces together and starts the UI.

```python
1  """Entry point for the Student Record Management console application."""
3  import os
4  import sys
6  from .manager import StudentManager
7  from .storage import JsonStorage
8  from .ui import run
```

- **Lines 6–8** — relative imports of the three components we need.

```python
10 DEFAULT_STORAGE = os.path.join("data", "students.json")
```

- **Line 10** — where records live. `os.path.join` builds the correct path separator for
  the OS (`data\students.json` on Windows, `data/students.json` elsewhere).

```python
13 def main() -> None:
14     """Launch the application."""
15     storage = JsonStorage(DEFAULT_STORAGE)
16     manager = StudentManager(storage)
17     print("Welcome to the Student Record Management System!")
18     print(f"Records are stored in: {DEFAULT_STORAGE}")
19     try:
20         run(manager)
21     except KeyboardInterrupt:
22         print("\nGoodbye!")
23         sys.exit(0)
```

- **Line 15** — create the storage object pointing at the JSON file.
- **Line 16** — create the manager. Its `__init__` immediately calls `load()`, so any
  previously saved students are already in memory before the menu starts.
- **Lines 17–18** — welcome banner.
- **Lines 19–23** — `run(manager)` starts the menu. A `KeyboardInterrupt` caught here is
  a final safety net: print goodbye and exit with code `0` (success).

```python
26 if __name__ == "__main__":
27     main()
```

- The standard guard: only run when executed directly. `python -m src.main` also works
  (the `-m` flag runs the module as a script).

---

## 10. `tests/test_student.py` — validation tests

Every test here checks the rules inside `src/student.py`. There are **14** of them.

### Imports (lines 1–3)

```python
1  import pytest
3  from src.student import Student, ValidationError, MIN_MARKS, MAX_MARKS, MIN_YEAR, MAX_YEAR
```

- **Line 1** — pytest is needed for `pytest.raises` and `pytest.mark.parametrize`.
- **Line 3** — the class, the error, and the boundary constants.

### `test_valid_student` (lines 6–12)

```python
6  def test_valid_student():
7      student = Student.create("S001", "Alice", "CSE", 2, 87.5)
8      assert student.student_id == "S001"
...
```

- Builds a valid student and asserts every field round-trips correctly. If any assertion
  fails, the test fails.

### `test_whitespace_stripped` (lines 15–19)

- Constructs a student with padded strings (`"  S001  "`, etc.) and asserts the stored
  values are trimmed — proving `__post_init__` strips whitespace.

### `test_empty_id_rejected` (lines 22–24)

```python
22 def test_empty_id_rejected():
23     with pytest.raises(ValidationError):
24         Student.create("", "Alice", "CSE", 2, 87.5)
```

- `with pytest.raises(ValidationError):` — this test **passes only if** constructing the
  student raises `ValidationError`. It proves empty IDs can't be created.

### `test_empty_name_rejected` / `test_empty_branch_rejected` (lines 27–34)

- The same idea for an all-whitespace name (`"   "`) and an empty branch.

### `@pytest.mark.parametrize` — many values, one test (lines 37–46)

```python
37 @pytest.mark.parametrize("year", [0, 6, -1, "abc", None])
38 def test_invalid_year_rejected(year):
39     with pytest.raises(ValidationError):
40         Student.create("S001", "Alice", "CSE", year, 87.5)
```

- **Line 37** — pytest runs this test **once per item** in the list: with year `0`, then
  `6`, then `-1`, then `"abc"`, then `None`. All must be rejected.
- **Lines 43–46** — the boundary *acceptance* test: `MIN_YEAR` (1) and `MAX_YEAR` (5)
  must both be accepted, so the range check is inclusive at the edges.

### Marks tests (lines 49–58)

- `test_invalid_marks_rejected` checks `MIN_MARKS - 1` (−1), `MAX_MARKS + 1` (101),
  `"abc"`, and `None` are all rejected.
- `test_boundary_marks_accepted` checks `0.0`, `100.0` (and the two constants again) are
  accepted — proving the 0–100 range is inclusive.

### Round-trip tests (lines 61–77)

```python
61 def test_to_dict_and_from_dict_roundtrip():
...
71     restored = Student.from_dict(data)
72     assert restored == student
```

- **Lines 61–72** — convert a student to a dict (`to_dict`), build a new student from
  that dict (`from_dict`), and assert the two are **equal**. Dataclass equality compares
  all fields, so this proves serialisation loses nothing.

```python
75 def test_from_dict_missing_field_rejected():
76     with pytest.raises(ValidationError):
77         Student.from_dict({"student_id": "S001", "name": "Alice"})
```

- **Lines 75–77** — a dict missing `year`/`marks` → those come back as `None` → rejected
  by validation. This is the test that protects the manager's "skip corrupt records" path.

---

## 11. `tests/test_storage.py` — storage tests

Four tests for the persistence layer, all using `tmp_path` (a pytest-built temp folder),
so they never touch the real `data/students.json`.

### `test_load_returns_empty_when_missing` (lines 8–10)

```python
8  def test_load_returns_empty_when_missing(tmp_path):
9      storage = JsonStorage(str(tmp_path / "missing.json"))
10     assert storage.load() == []
```

- `tmp_path / "missing.json"` builds a path (the `/` operator joins folders).
  The file doesn't exist, so `load()` must return `[]`.

### `test_save_and_load_roundtrip` (lines 13–18)

- Save a small list of records, then load it back and assert equality. Proves the
  save/load cycle is lossless.

### `test_load_corrupt_file_raises_and_backs_up` (lines 21–29)

```python
21 def test_load_corrupt_file_raises_and_backs_up(tmp_path):
22     path = str(tmp_path / "data.json")
23     with open(path, "w", encoding="utf-8") as handle:
24         handle.write("{ not valid json ")
25     storage = JsonStorage(path)
26     with pytest.raises(StorageError):
27         storage.load()
28     assert not __import__("os").path.exists(path)
29     assert __import__("os").path.exists(path + ".corrupt")
```

- **Lines 22–24** — deliberately write broken JSON to a file.
- **Lines 26–27** — `load()` must raise `StorageError`.
- **Lines 28–29** — and it must have *moved* the bad file out of the way: the original
  path no longer exists, and `path + ".corrupt"` does.
  (`__import__("os")` is a one-liner to get the `os` module without importing it at the
  top — a common trick in small tests.)

### `test_load_non_list_data_raises` (lines 32–38)

- Write valid JSON that is **not** a list (`{"not": "a list"}`), then assert `load()`
  raises `StorageError`. This covers the `isinstance(data, list)` check.

---

## 12. `tests/test_manager.py` — CRUD tests

Tests the business logic of `StudentManager`, each against a fresh manager backed by a
temp-file storage.

### The fixture and helper (lines 8–15)

```python
8  @pytest.fixture
9  def manager(tmp_path):
10     storage = JsonStorage(str(tmp_path / "students.json"))
11     return StudentManager(storage)
```

- **Lines 8–11** — `manager` is a fixture. Pytest injects a new one **for each test**
  (default `function` scope), giving every test a clean, isolated manager.

```python
14 def make_student(sid="S001", name="Alice", branch="CSE", year=2, marks=87.5):
15     return Student.create(sid, name, branch, year, marks)
```

- A convenience builder with defaults, so tests can write `make_student()` or override
  just one field: `make_student("S001", "Bob")`.

### The tests

| Test (line) | What it proves |
|---|---|
| `test_add_and_count` (18) | After adding, `count == 1` and `get_by_id("S001")` finds Alice. |
| `test_duplicate_id_rejected` (24) | Adding a second student with ID `S001` raises `DuplicateStudentError`. |
| `test_get_by_id_missing_returns_none` (30) | Unknown IDs return `None`, not an error. |
| `test_update_student` (34) | Updating marks and branch changes the stored record but keeps the ID. |
| `test_update_invalid_marks_rejected` (43) | `marks=150` raises `ValidationError` (via `Student.create` inside `update_student`). |
| `test_update_missing_student_raises` (49) | Updating an unknown ID raises `StudentNotFoundError`. |
| `test_update_unknown_field_raises` (54) | Passing `address="123 St"` (not an editable field) raises `ValueError`. |
| `test_delete_student` (60) | Delete works, then deleting again raises `StudentNotFoundError`. |
| `test_search_by_name_and_id` (68) | `"ali"` matches Alice only; `"S00"` matches both; `"zzz"` matches none — case-insensitive substring search. |

### `test_persistence_across_instances` (lines 76–82)

```python
76 def test_persistence_across_instances(tmp_path):
77     path = str(tmp_path / "students.json")
78     manager1 = StudentManager(JsonStorage(path))
79     manager1.add_student(make_student())
80     manager2 = StudentManager(JsonStorage(path))
81     assert manager2.count == 1
82     assert manager2.get_by_id("S001").name == "Alice"
```

- **Lines 76–82** — the most important test for "data survives restarts": create
  `manager1`, add a student (which triggers a save), then create a **brand new** manager
  on the same file. Because the second manager's `__init__` calls `load()`, it sees the
  data the first manager saved. This simulates quitting and relaunching the app.

---

## 13. `tests/test_ui.py` — end-to-end menu tests

These tests run the *actual menu loop* but feed it a fake list of answers, so the whole
app is exercised without a human at the keyboard.

### Helpers (lines 7–19)

```python
7  def make_manager(tmp_path):
8      storage = JsonStorage(str(tmp_path / "students.json"))
9      return StudentManager(storage)
```

- Builds a manager on a temp file (mirror of the manager-test fixture).

```python
12 def run_with_inputs(manager, inputs):
13     """Feed a list of inputs to the menu loop until it exits."""
14     queue = list(inputs)
15
16     def ask(prompt):
17         return queue.pop(0) if queue else "6"
18
19     ui.run(manager, ask=ask)
```

- **Line 14** — copy the inputs into a list used as a queue.
- **Lines 16–17** — define a local function `ask` (a *closure*) that returns the next
  queued answer, or `"6"` (exit) when the queue runs out. `queue.pop(0)` removes and
  returns the first item.
- **Line 19** — pass this fake `ask` into `ui.run`. This is dependency injection in
  action: the entire menu workflow runs, but answers come from the list instead of the
  keyboard.

### `test_full_crud_workflow` (lines 22–54)

```python
22 def test_full_crud_workflow(tmp_path, capsys):
```

- `capsys` captures everything the program prints (`print`, not `input`).

The inputs list (lines 26–48) is a script of a complete user session:

```
"1"        → Add Student
"S001", "Alice", "CSE", "2", "87.5"   → the five fields
"2"        → View All Students
"4"        → Update Student
"S001"     → which student
""         → keep name (blank)
"ECE"      → new branch
""         → keep year
"95"       → new marks
"2"        → view again
"3"        → search
"ali"      → search term
"5"        → delete
"S001", "y" → which student, confirm yes
"2"        → view (now empty)
"6"        → exit
```

```python
50     out = capsys.readouterr().out
51     assert "added successfully" in out
52     assert "ECE" in out
53     assert "deleted successfully" in out
54     assert "No student records found." in out
```

- **Line 50** — grab all the printed output.
- **Lines 51–54** — assert the key milestone messages all appeared. If the menu loop ever
  broke (e.g. a wrong prompt count causing a `queue.pop(0)` on an empty queue → it
  returns `"6"` and exits early), one of these assertions would fail.

### `test_invalid_choice_and_invalid_numbers` (lines 57–76)

- Feeds `"9"` (invalid menu choice), then `"abc"` as a year (invalid input → reprompt),
  then `"150"` as marks (out of range → reprompt), then valid values. Asserts the output
  contains `"Invalid choice"` and `"Invalid input"` — proving the re-prompt loops work.

### `test_duplicate_id_message` (lines 79–87)

- Pre-adds a student with ID `S001`, then tries to add another `S001`. Asserts the
  output contains `"already exists"` — the `DuplicateStudentError` message surfaced to
  the user.

### `test_missing_student_update_message` (lines 90–97)

- Feeds `["4", "ZZZ", "", "6"]` — update an unknown ID. The `_choose_student` loop prints
  `"No student found"` and re-prompts; the next (blank) answer cancels; `"6"` exits.
  Asserts `"No student found"` appeared.

### `render_table` tests (lines 100–110)

```python
100 def test_render_table_empty():
101     assert ui.render_table([]) == "No student records found."
```

- Empty input → the special message.

```python
104 def test_render_table_content():
105     students = [
106         Student.create("S001", "Alice", "CSE", 2, 87.5),
107         Student.create("S002", "Bob", "ECE", 1, 99.0),
108     ]
109     table = ui.render_table(students)
110     assert "ID" in table and "Name" in table and "Marks" in table
111     assert "S001" in table and "Alice" in table
```

- Two students → the table must contain the headers and the student data.

---

## 14. Data flow end-to-end

```
python main.py
    │  main.py:6  adds project root to sys.path
    │  main.py:8  imports src.main.main
    ▼
src/main.py:main()                          (src/main.py:13)
    │  JsonStorage("data/students.json")     (src/main.py:15)
    │  StudentManager(storage)               (src/main.py:16)
    │      └─ __init__ → load()              (src/manager.py:20-23)
    │          └─ JsonStorage.load()         (src/storage.py:18)
    │             ├─ file missing?      → []  (empty start)
    │             ├─ corrupt JSON?      → backup .corrupt + StorageError
    │             └─ valid list?        → list of dicts
    │          └─ Student.from_dict(...)     (src/manager.py:30)
    │             └─ __post_init__ validates → skips bad records
    ▼
ui.run(manager)                             (src/ui.py:191)
    │  while True:
    │      print_menu()                     (src/ui.py:176)
    │      choice = _ask(...)               (src/ui.py:211)
    │      actions[choice](manager)         (src/ui.py:222)
    │        ├─ add_student_flow   ──► Student.create → StudentManager.add_student ──► save
    │        ├─ view_students_flow ──► StudentManager.all_students → render_table
    │        ├─ search_students_flow ──► StudentManager.search
    │        ├─ update_student_flow ──► StudentManager.update_student ──► save
    │        └─ delete_student_flow ──► StudentManager.delete_student ──► save
    │
    └─ every save:  StudentManager.save (src/manager.py:36)
        └─ [s.to_dict() for s in students]
        └─ JsonStorage.save (src/storage.py:47)
            ├─ write to students.json.tmp
            ├─ os.replace(tmp, students.json)   ← atomic, never corrupt
            └─ cleanup temp file in finally
```

**The key idea:** the UI never touches files, and the manager never talks to the user.
The UI collects input → calls manager methods → the manager updates its in-memory list →
the manager asks the storage layer to persist. Each layer has one job.

---

## 15. How to run everything

```bash
# 1. Enter the project (Windows example)
cd projects/01-student-record-management

# 2. Run the app (no third-party dependencies needed — standard library only)
python main.py
#    or
python -m src.main

# 3. Run the full test suite (42 tests)
python -m pytest tests/ -v
```

---

## Glossary (quick lookup)

| Term | Meaning |
|---|---|
| CRUD | Create, Read, Update, Delete — the four basic data operations. |
| OOP | Object-Oriented Programming — bundling data + behaviour into classes. |
| Class / object | Blueprint / concrete instance made from it. |
| Dataclass | Decorator that auto-generates `__init__`/`__repr__`/equality. |
| `__post_init__` | Hook that runs after the dataclass constructor — used for validation. |
| Method | A function attached to a class. |
| Classmethod | A method that receives the class (`cls`), used as a factory. |
| Property | A method that reads like an attribute (`manager.count`). |
| Exception | An error object; raised with `raise`, caught with `try`/`except`. |
| Type hint | `-> int` etc.; documentation for readers and tools. |
| Module / package | A `.py` file / a folder with `__init__.py`. |
| Relative import | `from .student import ...` — import from the same package. |
| `if __name__ == "__main__"` | Run code only when the file is executed directly. |
| JSON | Text format for structured data; `json.load/dump` read/write it. |
| Atomic write | Write a temp file, then `os.replace` — never a half-written file. |
| `.strip()` | Removes surrounding whitespace from a string. |
| f-string | `f"..."` — inserts variable values into strings. |
| `.ljust(n)` | Pads a string to width `n` for table alignment. |
| pytest | Testing framework; `assert` + `pytest.raises` + fixtures. |
| Fixture | Reusable test setup (e.g. `tmp_path`, `capsys`). |
| Parametrize | Runs the same test with several values. |
| Dependency injection | Passing dependencies in as arguments so tests can substitute fakes. |
| Dispatch table | A dict mapping menu choices to handler functions. |
| Factory method | A named `@classmethod` that constructs instances. |
| `.get(key)` | Dict lookup that returns `None` (or a default) for missing keys. |
