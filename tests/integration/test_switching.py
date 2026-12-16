import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.errors import RustDeskError
from src.models.server_profile import RustDeskSettings
from src.rustdesk.profile_applier import ProfileApplier
from src.rustdesk.rustdesk_cli import RustDeskCli

FAKE = Path(__file__).parent / "fake_rustdesk.py"
PROJECT_DIR = Path(__file__).resolve().parents[2]


@pytest.fixture
def applier(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ProfileApplier:
    monkeypatch.setenv("FAKE_RUSTDESK_STATE", str(tmp_path / "state.json"))
    monkeypatch.delenv("FAKE_RUSTDESK_DENY", raising=False)
    return ProfileApplier(RustDeskCli([sys.executable, str(FAKE)]))


def test_apply_and_read_back_through_real_subprocess(applier: ProfileApplier) -> None:
    first = RustDeskSettings("a.example", "relay.a", "https://api.a", "KA=")
    second = RustDeskSettings("b.example", "", "", "KB=")
    applier.apply(first)
    assert applier.current() == first
    applier.apply(second)  # empty values must clear relay and api
    assert applier.current() == second


def test_non_admin_answer_raises(applier: ProfileApplier, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FAKE_RUSTDESK_DENY", "1")
    with pytest.raises(RustDeskError, match="administrator"):
        applier.current()


def run_main(args: list[str], profiles: Path) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "RUSTDESK_SWITCHER_PROFILES": str(profiles)}
    return subprocess.run(
        [sys.executable, str(PROJECT_DIR / "main.py"), *args], capture_output=True, text=True, env=env, timeout=60
    )


def test_main_list_prints_profiles(tmp_path: Path) -> None:
    profiles = tmp_path / "profiles.json"
    data = {"profiles": [{"name": "home", "id_server": "home.example"}, {"name": "work", "id_server": "w.example"}]}
    profiles.write_text(json.dumps(data), encoding="utf-8")
    result = run_main(["list"], profiles)
    assert result.returncode == 0, result.stderr
    assert "home: home.example" in result.stdout
    assert "work: w.example" in result.stdout


def test_main_reports_missing_profiles_file(tmp_path: Path) -> None:
    result = run_main(["list"], tmp_path / "missing.json")
    assert result.returncode == 1
    assert "missing.json" in result.stdout
