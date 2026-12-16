"""Reruns this program with admin rights and shows the elevated run's output in the calling terminal.

The elevated child runs in its own console, so it copies its log to a temp file that is replayed here.
"""

import os
import sys
import tempfile
from pathlib import Path
from typing import Callable

from src.app_logger import AppLogger
from src.constants import ARG_LOG_FILE
from src.elevation import run_elevated

Elevate = Callable[[str, list[str], Path, bool], int]


class ElevatedRelauncher:
    def __init__(self, logger: AppLogger, main_script: Path, elevate: Elevate = run_elevated) -> None:
        self._logger = logger
        self._main_script = main_script
        self._elevate = elevate

    def run(self, argv: list[str], show_window: bool) -> int:
        handle, name = tempfile.mkstemp(prefix="rustdesk-switcher-", suffix=".log")
        os.close(handle)
        log_file = Path(name)
        try:
            self._logger.debug("Not running as administrator; relaunching with a UAC prompt.")
            args = [str(self._main_script), ARG_LOG_FILE, str(log_file), *argv]
            exit_code = self._elevate(sys.executable, args, self._main_script.parent, show_window)
            for line in log_file.read_text(encoding="utf-8").splitlines():
                self._logger.info(line)
            return exit_code
        finally:
            log_file.unlink(missing_ok=True)
