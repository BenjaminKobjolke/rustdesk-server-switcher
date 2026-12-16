"""Server profile model and the four RustDesk options it sets."""

from dataclasses import dataclass, fields
from enum import Enum
from typing import Mapping

from src.errors import ProfileError


class RustDeskOption(Enum):
    """The single source of truth for RustDesk's `--option` names."""

    ID_SERVER = "custom-rendezvous-server"
    RELAY_SERVER = "relay-server"
    API_SERVER = "api-server"
    KEY = "key"


@dataclass(frozen=True)
class RustDeskSettings:
    """The values of the RustDesk "ID/Relay server" dialog."""

    id_server: str
    relay_server: str
    api_server: str
    key: str

    def option_values(self) -> dict[RustDeskOption, str]:
        return {option: getattr(self, name) for option, name in FIELD_BY_OPTION.items()}

    @classmethod
    def from_options(cls, values: Mapping[RustDeskOption, str]) -> "RustDeskSettings":
        return cls(**{name: values[option] for option, name in FIELD_BY_OPTION.items()})


# The one mapping between RustDesk options and RustDeskSettings fields, used in both directions.
FIELD_BY_OPTION: dict[RustDeskOption, str] = {
    RustDeskOption.ID_SERVER: "id_server",
    RustDeskOption.RELAY_SERVER: "relay_server",
    RustDeskOption.API_SERVER: "api_server",
    RustDeskOption.KEY: "key",
}


REQUIRED_FIELDS = ("name", "id_server")


@dataclass(frozen=True)
class ServerProfile:
    name: str
    settings: RustDeskSettings

    def matches(self, current: RustDeskSettings) -> bool:
        return self.settings == current

    @classmethod
    def from_dict(cls, data: object) -> "ServerProfile":
        """Validate one profile entry from the profiles file."""
        if not isinstance(data, dict):
            raise ProfileError(f"Profile entry must be an object, got: {data!r}")
        keys = ("name", *(f.name for f in fields(RustDeskSettings)))
        values: dict[str, str] = {}
        for key in keys:
            value = data.get(key, "")
            if not isinstance(value, str):
                raise ProfileError(f"Profile field '{key}' must be a string, got: {value!r}")
            values[key] = value.strip()
        for key in REQUIRED_FIELDS:
            if not values[key]:
                raise ProfileError(f"Profile field '{key}' is required: {data!r}")
        name = values.pop("name")
        return cls(name=name, settings=RustDeskSettings(**values))
