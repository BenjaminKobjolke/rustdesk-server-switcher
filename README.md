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

### Restarting RustDesk

You do not need to restart RustDesk after a switch, and the tool does not restart it. `RustDesk.exe --option` passes
each value to the running RustDesk service, which saves it and connects to the new server on its own. An open
RustDesk window can show the old server or "not ready" for a few seconds. Reopen the window if it does not update.
If a switch does not take effect, restart the service as administrator: `net stop rustdesk`, then `net start rustdesk`.

## Where RustDesk stores the settings

RustDesk keeps these values in `RustDesk2.toml`, in the `[options]` section:

```toml
[options]
custom-rendezvous-server = 'rustdesk.example.com'   # ID server
relay-server = ''
api-server = ''
key = 'PUBLIC-KEY-OF-THIS-SERVER='
```

There can be two copies of this file:

- User copy: `%APPDATA%\RustDesk\config\RustDesk2.toml`
- Service copy: `C:\Windows\ServiceProfiles\LocalService\AppData\Roaming\RustDesk\config\RustDesk2.toml`

When RustDesk runs as a Windows service, the service copy is the one that counts. Only an administrator can read
or change it, which is why `current` and `use` need administrator rights. The tool does not edit these files;
it goes through `RustDesk.exe --option`.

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
