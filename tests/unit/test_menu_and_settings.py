from pathlib import Path

import pytest

from src import menu
from src.config.settings import DEFAULT_RUSTDESK_EXE, Settings
from src.errors import AppError


def test_menu_refuses_without_tty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(menu, "_has_console", lambda: False)
    with pytest.raises(AppError, match="terminal"):
        menu.show_menu(["a"], "title")


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in ("RUSTDESK_EXE", "RUSTDESK_SWITCHER_PROFILES", "LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)
    settings = Settings.from_env(tmp_path)
    assert settings.rustdesk_exe == Path(DEFAULT_RUSTDESK_EXE)
    assert settings.profiles_path == tmp_path / "profiles.json"
    assert settings.log_level == "INFO"


def test_settings_env_overrides(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("RUSTDESK_EXE", "C:/rd.exe")
    monkeypatch.setenv("RUSTDESK_SWITCHER_PROFILES", "C:/p.json")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    settings = Settings.from_env(tmp_path)
    assert settings.rustdesk_exe == Path("C:/rd.exe")
    assert settings.profiles_path == Path("C:/p.json")
    assert settings.log_level == "DEBUG"
