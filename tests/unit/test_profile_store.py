import json
from pathlib import Path

import pytest

from src.errors import ProfileError
from src.profiles.profile_store import ProfileStore


def write(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "profiles.json"
    path.write_text(content, encoding="utf-8")
    return path


def test_load_returns_profiles_in_file_order(tmp_path: Path) -> None:
    data = {"profiles": [{"name": "a", "id_server": "a.example"}, {"name": "b", "id_server": "b.example"}]}
    profiles = ProfileStore(write(tmp_path, json.dumps(data))).load()
    assert [p.name for p in profiles] == ["a", "b"]


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        json.dumps({"other": []}),
        json.dumps({"profiles": {}}),
        json.dumps({"profiles": []}),
        json.dumps([]),
        json.dumps({"profiles": [{"name": "a", "id_server": "x"}, {"name": "A", "id_server": "y"}]}),
    ],
)
def test_load_rejects_invalid_files(tmp_path: Path, content: str) -> None:
    with pytest.raises(ProfileError):
        ProfileStore(write(tmp_path, content)).load()


def test_load_missing_file_names_the_path(tmp_path: Path) -> None:
    missing = tmp_path / "nope.json"
    with pytest.raises(ProfileError, match="nope.json"):
        ProfileStore(missing).load()


def test_find_is_case_insensitive(tmp_path: Path) -> None:
    data = {"profiles": [{"name": "Home", "id_server": "a.example"}]}
    store = ProfileStore(write(tmp_path, json.dumps(data)))
    assert store.find("home").name == "Home"
    with pytest.raises(ProfileError, match="work"):
        store.find("work")
