import pytest

from src.errors import ProfileError
from src.models.server_profile import RustDeskOption, RustDeskSettings, ServerProfile

VALID = {"name": "home", "id_server": "id.example", "relay_server": "relay.example", "api_server": "", "key": "K="}


def test_from_dict_reads_all_fields() -> None:
    profile = ServerProfile.from_dict(VALID)
    assert profile.name == "home"
    assert profile.settings == RustDeskSettings("id.example", "relay.example", "", "K=")


def test_optional_fields_default_to_empty() -> None:
    profile = ServerProfile.from_dict({"name": "min", "id_server": "id.example"})
    assert profile.settings == RustDeskSettings("id.example", "", "", "")


@pytest.mark.parametrize(
    "data",
    [
        {"id_server": "id.example"},
        {"name": "x"},
        {"name": "", "id_server": "id.example"},
        {"name": "x", "id_server": "  "},
        {"name": "x", "id_server": "id.example", "key": 5},
        "not a dict",
    ],
)
def test_from_dict_rejects_invalid(data: object) -> None:
    with pytest.raises(ProfileError):
        ServerProfile.from_dict(data)


def test_option_values_cover_every_option() -> None:
    values = RustDeskSettings("a", "b", "c", "d").option_values()
    assert set(values) == set(RustDeskOption)
    assert values[RustDeskOption.ID_SERVER] == "a"
    assert values[RustDeskOption.KEY] == "d"


def test_from_options_round_trips() -> None:
    settings = RustDeskSettings("a", "b", "c", "d")
    assert RustDeskSettings.from_options(settings.option_values()) == settings


def test_matches_compares_settings() -> None:
    profile = ServerProfile.from_dict(VALID)
    assert profile.matches(RustDeskSettings("id.example", "relay.example", "", "K="))
    assert not profile.matches(RustDeskSettings("other", "relay.example", "", "K="))
