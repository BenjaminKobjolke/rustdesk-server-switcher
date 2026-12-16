from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.app_logger import AppLogger
from src.cli import SwitcherCli, parse_args
from src.errors import ProfileError
from src.models.cli_args import Command
from src.models.server_profile import RustDeskSettings, ServerProfile
from src.profiles.profile_store import ProfileStore
from src.rustdesk.profile_applier import ProfileApplier

HOME = ServerProfile("home", RustDeskSettings("home.example", "", "", "H="))
WORK = ServerProfile("work", RustDeskSettings("work.example", "relay.work", "", "W="))


@pytest.fixture
def store() -> MagicMock:
    mock = MagicMock(spec=ProfileStore)
    mock.load.return_value = [HOME, WORK]
    mock.find.side_effect = lambda name: {"home": HOME, "work": WORK}[name]
    return mock


@pytest.fixture
def applier() -> MagicMock:
    mock = MagicMock(spec=ProfileApplier)
    mock.current.return_value = HOME.settings
    return mock


@pytest.fixture
def logger() -> MagicMock:
    return MagicMock(spec=AppLogger)


def logged_text(logger: MagicMock) -> str:
    return " ".join(str(c.args[0]) for c in logger.info.call_args_list)


def make_cli(store: MagicMock, applier: MagicMock, logger: MagicMock) -> SwitcherCli:
    return SwitcherCli(store, applier, logger)


@pytest.mark.parametrize(
    ("argv", "command", "name", "admin"),
    [
        ([], Command.MENU, None, True),
        (["list"], Command.LIST, None, False),
        (["current"], Command.CURRENT, None, True),
        (["use", "work"], Command.USE, "work", True),
    ],
)
def test_parse_args(argv: list[str], command: Command, name: str | None, admin: bool) -> None:
    args = parse_args(argv)
    assert args.command is command
    assert args.profile_name == name
    assert args.command.needs_admin is admin
    assert args.log_file is None


def test_parse_args_reads_hidden_log_file() -> None:
    assert parse_args(["--log-file", "x.log", "list"]).log_file == Path("x.log")


def test_list_does_not_touch_rustdesk(store: MagicMock, applier: MagicMock, logger: MagicMock) -> None:
    make_cli(store, applier, logger).run(parse_args(["list"]))
    applier.current.assert_not_called()
    logged = logged_text(logger)
    assert "home.example" in logged and "work.example" in logged


def test_use_applies_named_profile(store: MagicMock, applier: MagicMock, logger: MagicMock) -> None:
    make_cli(store, applier, logger).run(parse_args(["use", "work"]))
    applier.apply.assert_called_once_with(WORK.settings)


def test_use_unknown_profile_propagates(store: MagicMock, applier: MagicMock, logger: MagicMock) -> None:
    store.find.side_effect = ProfileError("unknown")
    with pytest.raises(ProfileError):
        make_cli(store, applier, logger).run(parse_args(["use", "nope"]))
    applier.apply.assert_not_called()


def test_current_names_matching_profile(store: MagicMock, applier: MagicMock, logger: MagicMock) -> None:
    make_cli(store, applier, logger).run(parse_args(["current"]))
    logged = logged_text(logger)
    assert "home" in logged


def test_menu_marks_active_and_applies_choice(
    monkeypatch: pytest.MonkeyPatch, store: MagicMock, applier: MagicMock, logger: MagicMock
) -> None:
    seen: list[list[str]] = []

    def fake_menu(options: list[str], title: str, **kwargs: object) -> int:
        seen.append(options)
        return 1

    monkeypatch.setattr("src.menu.show_menu", fake_menu)
    make_cli(store, applier, logger).run(parse_args([]))
    assert "*" in seen[0][0] and "*" not in seen[0][1]
    assert seen[0][-1] == "Cancel"
    applier.apply.assert_called_once_with(WORK.settings)


def test_menu_cancel_applies_nothing(
    monkeypatch: pytest.MonkeyPatch, store: MagicMock, applier: MagicMock, logger: MagicMock
) -> None:
    monkeypatch.setattr("src.menu.show_menu", lambda options, title, **kw: len(options) - 1)
    make_cli(store, applier, logger).run(parse_args([]))
    applier.apply.assert_not_called()
