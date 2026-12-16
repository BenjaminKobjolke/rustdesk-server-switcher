"""Argument parsing and the four commands: menu, list, current, use <name>."""

import argparse
from pathlib import Path

from src import menu
from src.app_logger import AppLogger
from src.constants import (
    ARG_LOG_FILE,
    CMD_CURRENT,
    CMD_LIST,
    CMD_USE,
    EMPTY_VALUE,
    MENU_ACTIVE_MARK,
    MENU_CANCEL,
    MENU_INACTIVE_MARK,
    MENU_TITLE,
    NO_MATCHING_PROFILE,
)
from src.models.cli_args import CliArgs, Command
from src.models.server_profile import RustDeskSettings, ServerProfile
from src.profiles.profile_store import ProfileStore
from src.rustdesk.profile_applier import ProfileApplier


def parse_args(argv: list[str]) -> CliArgs:
    parser = argparse.ArgumentParser(
        prog="rustdesk-switch", description="Switch the RustDesk ID/relay/API server and key between profiles."
    )
    parser.add_argument(ARG_LOG_FILE, type=Path, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command")
    sub.add_parser(CMD_LIST, help="list profiles (no admin needed)")
    sub.add_parser(CMD_CURRENT, help="show RustDesk's current settings and the matching profile")
    use = sub.add_parser(CMD_USE, help="apply a profile by name")
    use.add_argument("name")
    parsed = parser.parse_args(argv)
    command = Command(parsed.command) if parsed.command else Command.MENU
    return CliArgs(command=command, profile_name=getattr(parsed, "name", None), log_file=parsed.log_file)


def describe(settings: RustDeskSettings) -> str:
    return ", ".join(f"{option.value}={value or EMPTY_VALUE}" for option, value in settings.option_values().items())


class SwitcherCli:
    def __init__(self, store: ProfileStore, applier: ProfileApplier, logger: AppLogger) -> None:
        self._store = store
        self._applier = applier
        self._logger = logger

    def run(self, args: CliArgs) -> None:
        if args.command is Command.LIST:
            self._list()
        elif args.command is Command.CURRENT:
            self._current()
        elif args.command is Command.USE:
            assert args.profile_name is not None  # argparse requires the name for `use`
            self._apply(self._store.find(args.profile_name))
        else:
            self._menu()

    def _list(self) -> None:
        for profile in self._store.load():
            self._logger.info(f"{profile.name}: {profile.settings.id_server}")

    def _current(self) -> None:
        current = self._applier.current()
        active = self._active_profile(self._store.load(), current)
        self._logger.info(describe(current))
        self._logger.info(f"Profile: {active.name if active else NO_MATCHING_PROFILE}")

    def _menu(self) -> None:
        profiles = self._store.load()
        active = self._active_profile(profiles, self._applier.current())
        labels = [
            f"{MENU_ACTIVE_MARK if p is active else MENU_INACTIVE_MARK}{p.name}  ({p.settings.id_server})"
            for p in profiles
        ]
        index = menu.show_menu(
            [*labels, MENU_CANCEL], MENU_TITLE, default_index=profiles.index(active) if active else 0
        )
        if index < len(profiles):
            self._apply(profiles[index])

    def _apply(self, profile: ServerProfile) -> None:
        self._logger.info(f"Applying profile '{profile.name}' ...")
        self._applier.apply(profile.settings)
        self._logger.info(f"RustDesk now uses profile '{profile.name}': {describe(profile.settings)}")

    @staticmethod
    def _active_profile(profiles: list[ServerProfile], current: RustDeskSettings) -> ServerProfile | None:
        return next((p for p in profiles if p.matches(current)), None)
