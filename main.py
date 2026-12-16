"""Entry point: builds the services, relaunches elevated when needed, and handles every AppError."""

import sys
from pathlib import Path

from src.app_logger import AppLogger
from src.cli import SwitcherCli, parse_args
from src.config.settings import Settings
from src.constants import EXIT_ERROR, EXIT_OK
from src.elevated_relauncher import ElevatedRelauncher
from src.elevation import is_admin
from src.errors import AppError, ElevationError
from src.models.cli_args import Command
from src.profiles.profile_store import ProfileStore
from src.rustdesk.profile_applier import ProfileApplier
from src.rustdesk.rustdesk_cli import RustDeskCli

PROJECT_DIR = Path(__file__).resolve().parent


def run(argv: list[str]) -> int:
    settings = Settings.from_env(PROJECT_DIR)
    args = parse_args(argv)
    AppLogger.configure(settings.log_level, args.log_file)
    logger = AppLogger("rustdesk_switcher")
    try:
        if args.command.needs_admin and not is_admin():
            if args.log_file is not None:
                # We are already the elevated child; relaunching again would loop.
                raise ElevationError("Still not administrator after the UAC prompt.")
            relauncher = ElevatedRelauncher(logger, Path(__file__).resolve())
            return relauncher.run(argv, show_window=args.command is Command.MENU)
        store = ProfileStore(settings.profiles_path)
        applier = ProfileApplier(RustDeskCli([str(settings.rustdesk_exe)]))
        SwitcherCli(store, applier, logger).run(args)
    except AppError as exc:
        logger.error(f"Error: {exc}")
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
