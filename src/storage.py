"""Persistent JSON storage for student records with graceful error handling."""

import json
import os
from typing import List, Dict


class StorageError(Exception):
    """Raised when the storage file cannot be read or written."""


class JsonStorage:
    """Stores a list of student dictionaries in a JSON file."""

    def __init__(self, file_path: str) -> None:
        self.file_path = file_path

    def load(self) -> List[Dict]:
        """Load records from the JSON file.

        Returns an empty list when the file does not exist yet.
        Raises StorageError when the file is corrupted and cannot be repaired.
        """
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except json.JSONDecodeError:
            backup = f"{self.file_path}.corrupt"
            try:
                os.replace(self.file_path, backup)
            except OSError:
                pass
            raise StorageError(
                f"Storage file '{self.file_path}' was corrupted. "
                f"It has been backed up to '{backup}'. Start with an empty store."
            )
        except OSError as exc:
            raise StorageError(f"Could not read '{self.file_path}': {exc}") from exc
        if not isinstance(data, list):
            raise StorageError(
                f"Storage file '{self.file_path}' does not contain a list of records."
            )
        return data

    def save(self, records: List[Dict]) -> None:
        """Write records to the JSON file atomically."""
        directory = os.path.dirname(os.path.abspath(self.file_path))
        os.makedirs(directory, exist_ok=True)
        temp_path = f"{self.file_path}.tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as handle:
                json.dump(records, handle, indent=2)
            os.replace(temp_path, self.file_path)
        except OSError as exc:
            raise StorageError(f"Could not write '{self.file_path}': {exc}") from exc
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
