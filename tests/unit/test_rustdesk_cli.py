import pytest

from src.errors import RustDeskError
from src.models.server_profile import RustDeskOption
from src.rustdesk.rustdesk_cli import RustDeskCli


class RecordingRunner:
    def __init__(self, output: str = "") -> None:
        self.output = output
        self.calls: list[list[str]] = []

    def __call__(self, args: list[str]) -> str:
        self.calls.append(args)
        return self.output


def test_get_option_strips_output() -> None:
    runner = RecordingRunner("xida.me\r\n")
    cli = RustDeskCli(["rd.exe"], runner)
    assert cli.get_option(RustDeskOption.ID_SERVER) == "xida.me"
    assert runner.calls == [["rd.exe", "--option", "custom-rendezvous-server"]]


@pytest.mark.parametrize("value", ["relay.example", ""])
def test_set_option_passes_value_even_when_empty(value: str) -> None:
    runner = RecordingRunner()
    RustDeskCli(["rd.exe"], runner).set_option(RustDeskOption.RELAY_SERVER, value)
    assert runner.calls == [["rd.exe", "--option", "relay-server", value]]


def test_admin_message_raises() -> None:
    runner = RecordingRunner("Installation and administrative privileges required!\n")
    with pytest.raises(RustDeskError, match="admin"):
        RustDeskCli(["rd.exe"], runner).get_option(RustDeskOption.KEY)


def test_missing_executable_raises() -> None:
    def runner(args: list[str]) -> str:
        raise FileNotFoundError(args[0])

    with pytest.raises(RustDeskError, match="rd.exe"):
        RustDeskCli(["rd.exe"], runner).get_option(RustDeskOption.KEY)
