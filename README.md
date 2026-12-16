# RustDesk Server Switcher

Switches the RustDesk client between named server profiles: ID server, relay server, API server and key.
These are the same four values as in RustDesk's "ID/Relay server" dialog, so you no longer need to type them by hand.

It uses RustDesk's own command line, `RustDesk.exe --option <name> [value]`, then reads every value back
to check that RustDesk kept it. RustDesk only answers this command with administrator rights. The tool
therefore asks for them with a UAC prompt when it is not started as administrator.

## Requirements

- Windows with RustDesk installed (tested with 1.5.3)
- Python 3.11+ and [uv](https://docs.astral.sh/uv/)

## Installation

```
install.bat
copy profiles.example.json profiles.json
```

Then edit `profiles.json` (it is gitignored).

## Profiles file

```json
{
  "profiles": [
    {
      "name": "home",
      "id_server": "rustdesk.example.com",
      "relay_server": "",
      "api_server": "",
      "key": "PUBLIC-KEY-OF-THIS-SERVER="
    }
  ]
}
```

- `name` and `id_server` are required. Profile names are matched case-insensitively.
- An empty `relay_server`, `api_server` or `key` clears that field in RustDesk.
- `key` is the server's public key, the same value as in the RustDesk dialog.

## Usage

```
start.bat              arrow-key menu, the active profile is marked with *
start.bat list         list profiles (no admin needed)
start.bat current      show RustDesk's current values and which profile they match
start.bat use <name>   apply a profile
```

Without administrator rights, `current`, `use` and the menu ask for them with a UAC prompt.
- `current` and `use` run elevated in a hidden window. Their output appears in your terminal, and the exit code is passed on: 0 means success.
- The menu opens in a new elevated console window.

## Configuration

Environment variables (all optional):

| Variable | Default | Meaning |
|---|---|---|
| `RUSTDESK_EXE` | `C:\Program Files\RustDesk\RustDesk.exe` | RustDesk executable |
| `RUSTDESK_SWITCHER_PROFILES` | `profiles.json` next to `main.py` | profiles file |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |

## Development

```
tools\run_tests.bat               unit tests
tools\run_integration_tests.bat   integration tests (real subprocess against a fake RustDesk, no admin)
tools\analyze_code.bat            ruff check, ruff format --check, mypy
tools\menu_smoke.bat              manual check: menu still takes arrow keys after a child process
tools\graphify_update.bat         refresh the code graph (graphify)
update.bat                        upgrade dependencies, lint, test
```

Dependencies: `pick[blessed]` (menu). Dev: `ruff`, `mypy`, `pytest`.
