"""Loads and validates the server profiles file (JSON)."""

import json
from pathlib import Path

from src.constants import PROFILES_EXAMPLE_FILE_NAME, PROFILES_KEY
from src.errors import ProfileError
from src.models.server_profile import ServerProfile


class ProfileStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> list[ServerProfile]:
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise ProfileError(
                f"Profiles file not found: {self._path}. Copy {PROFILES_EXAMPLE_FILE_NAME} to start one."
            ) from None
        except json.JSONDecodeError as exc:
            raise ProfileError(f"Profiles file is not valid JSON: {self._path}: {exc}") from None

        entries = data.get(PROFILES_KEY) if isinstance(data, dict) else None
        if not isinstance(entries, list) or not entries:
            raise ProfileError(f"Profiles file needs a non-empty '{PROFILES_KEY}' list: {self._path}")

        profiles = [ServerProfile.from_dict(entry) for entry in entries]
        names = [p.name.casefold() for p in profiles]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise ProfileError(f"Duplicate profile names (case-insensitive): {', '.join(duplicates)}")
        return profiles

    def find(self, name: str) -> ServerProfile:
        for profile in self.load():
            if profile.name.casefold() == name.casefold():
                return profile
        raise ProfileError(f"No profile named '{name}' in {self._path}")
