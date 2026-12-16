"""Central settings. Environment variables override the defaults (see README)."""

import os
from dataclasses import dataclass
from pathlib import Path

from src.constants import PROFILES_FILE_NAME

DEFAULT_RUSTDESK_EXE = r"C:\Program Files\RustDesk\RustDesk.exe"
DEFAULT_LOG_LEVEL = "INFO"


@dataclass(frozen=True)
class Settings:
    rustdesk_exe: Path
    profiles_path: Path
    log_level: str

    @classmethod
    def from_env(cls, project_dir: Path) -> "Settings":
        return cls(
            rustdesk_exe=Path(os.getenv("RUSTDESK_EXE", DEFAULT_RUSTDESK_EXE)),
            profiles_path=Path(os.getenv("RUSTDESK_SWITCHER_PROFILES", str(project_dir / PROFILES_FILE_NAME))),
            log_level=os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL).upper(),
        )
