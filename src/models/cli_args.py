"""Typed command-line arguments."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from src.constants import CMD_CURRENT, CMD_LIST, CMD_MENU, CMD_USE


class Command(Enum):
    MENU = CMD_MENU
    LIST = CMD_LIST
    CURRENT = CMD_CURRENT
    USE = CMD_USE

    @property
    def needs_admin(self) -> bool:
        """Only commands that talk to RustDesk need admin; `list` reads the profiles file only."""
        return self is not Command.LIST


@dataclass(frozen=True)
class CliArgs:
    command: Command
    profile_name: str | None = None
    log_file: Path | None = None
