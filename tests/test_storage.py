import json

import pytest

from src.storage import JsonStorage, StorageError


def test_load_returns_empty_when_missing(tmp_path):
    storage = JsonStorage(str(tmp_path / "missing.json"))
    assert storage.load() == []


def test_save_and_load_roundtrip(tmp_path):
    path = str(tmp_path / "data.json")
    storage = JsonStorage(path)
    records = [{"student_id": "S001", "name": "Alice"}]
    storage.save(records)
    assert storage.load() == records


def test_load_corrupt_file_raises_and_backs_up(tmp_path):
    path = str(tmp_path / "data.json")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("{ not valid json ")
    storage = JsonStorage(path)
    with pytest.raises(StorageError):
        storage.load()
    assert not __import__("os").path.exists(path)
    assert __import__("os").path.exists(path + ".corrupt")


def test_load_non_list_data_raises(tmp_path):
    path = str(tmp_path / "data.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"not": "a list"}, handle)
    storage = JsonStorage(path)
    with pytest.raises(StorageError):
        storage.load()
