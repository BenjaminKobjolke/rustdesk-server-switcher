"""Central logger. Every module logs through AppLogger; it is also the user-facing output channel."""

import logging
import sys
from pathlib import Path


class AppLogger:
    def __init__(self, name: str) -> None:
        self._logger = logging.getLogger(name)

    @staticmethod
    def configure(level: str, log_file: Path | None = None) -> None:
        """Set the level for all loggers; optionally copy output to log_file (elevated child run)."""
        handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
        if log_file is not None:
            handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
        logging.basicConfig(level=level, format="%(message)s", handlers=handlers, force=True)

    def debug(self, message: str) -> None:
        self._logger.debug(message)

    def info(self, message: str) -> None:
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    def error(self, message: str) -> None:
        self._logger.error(message)
