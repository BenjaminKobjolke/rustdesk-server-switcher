"""Applies RustDeskSettings to RustDesk and verifies them by reading them back."""

from src.errors import RustDeskError
from src.models.server_profile import RustDeskOption, RustDeskSettings
from src.rustdesk.rustdesk_cli import RustDeskCli


class ProfileApplier:
    def __init__(self, cli: RustDeskCli) -> None:
        self._cli = cli

    def current(self) -> RustDeskSettings:
        return RustDeskSettings.from_options({option: self._cli.get_option(option) for option in RustDeskOption})

    def apply(self, settings: RustDeskSettings) -> None:
        wanted = settings.option_values()
        for option, value in wanted.items():
            self._cli.set_option(option, value)
        actual = self.current().option_values()
        wrong = [option.value for option in RustDeskOption if actual[option] != wanted[option]]
        if wrong:
            raise RustDeskError(f"RustDesk did not keep these options: {', '.join(wrong)}")
