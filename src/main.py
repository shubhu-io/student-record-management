"""Entry point for the Student Record Management console application."""

import os
import sys

from .manager import StudentManager
from .storage import JsonStorage
from .ui import run

DEFAULT_STORAGE = os.path.join("data", "students.json")


def main() -> None:
    """Launch the application."""
    storage = JsonStorage(DEFAULT_STORAGE)
    manager = StudentManager(storage)
    print("Welcome to the Student Record Management System!")
    print(f"Records are stored in: {DEFAULT_STORAGE}")
    try:
        run(manager)
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
