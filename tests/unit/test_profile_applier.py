from unittest.mock import MagicMock

import pytest

from src.errors import RustDeskError
from src.models.server_profile import RustDeskOption, RustDeskSettings
from src.rustdesk.profile_applier import ProfileApplier
from src.rustdesk.rustdesk_cli import RustDeskCli

TARGET = RustDeskSettings("id.example", "", "https://api.example", "K=")


def fake_cli(state: dict[RustDeskOption, str], ignore_sets: bool = False) -> MagicMock:
    cli = MagicMock(spec=RustDeskCli)
    cli.get_option.side_effect = lambda option: state.get(option, "")

    def set_option(option: RustDeskOption, value: str) -> None:
        if not ignore_sets:
            state[option] = value

    cli.set_option.side_effect = set_option
    return cli


def test_apply_sets_every_option_and_verifies() -> None:
    state: dict[RustDeskOption, str] = {RustDeskOption.RELAY_SERVER: "old.relay"}
    cli = fake_cli(state)
    ProfileApplier(cli).apply(TARGET)
    assert state == TARGET.option_values()
    assert cli.set_option.call_count == len(RustDeskOption)


def test_apply_raises_when_readback_differs() -> None:
    cli = fake_cli({}, ignore_sets=True)
    with pytest.raises(RustDeskError, match="custom-rendezvous-server"):
        ProfileApplier(cli).apply(TARGET)


def test_current_reads_all_options() -> None:
    cli = fake_cli(dict(TARGET.option_values()))
    assert ProfileApplier(cli).current() == TARGET
