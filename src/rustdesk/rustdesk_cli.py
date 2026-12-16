"""Reads and writes single RustDesk options through `RustDesk.exe --option` (needs admin)."""

import subprocess
from typing import Callable, Sequence

from src.constants import ADMIN_REQUIRED_MARKER
from src.errors import RustDeskError
from src.models.server_profile import RustDeskOption

Runner = Callable[[list[str]], str]

RUN_TIMEOUT_SECONDS = 30


def run_command(args: list[str]) -> str:
    """Run args and return stdout + stderr."""
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=RUN_TIMEOUT_SECONDS, check=False)
    except subprocess.TimeoutExpired:
        raise RustDeskError(f"RustDesk did not answer within {RUN_TIMEOUT_SECONDS}s: {' '.join(args)}") from None
    return result.stdout + result.stderr


class RustDeskCli:
    def __init__(self, command: Sequence[str], runner: Runner = run_command) -> None:
        """command: how to start RustDesk, e.g. [r"C:\\Program Files\\RustDesk\\RustDesk.exe"]."""
        self._command = list(command)
        self._runner = runner

    def get_option(self, option: RustDeskOption) -> str:
        return self._run([option.value]).strip()

    def set_option(self, option: RustDeskOption, value: str) -> None:
        # An empty value is passed on as "" so RustDesk clears the field.
        self._run([option.value, value])

    def _run(self, option_args: list[str]) -> str:
        args = [*self._command, "--option", *option_args]
        try:
            output = self._runner(args)
        except FileNotFoundError:
            raise RustDeskError(f"RustDesk executable not found: {self._command[0]}") from None
        if ADMIN_REQUIRED_MARKER in output.lower():
            raise RustDeskError("RustDesk refused: administrator rights are required to read or set options.")
        return output
