"""Stand-in for `RustDesk.exe --option <name> [value]` used by the integration tests.

Options are kept in the JSON file named by FAKE_RUSTDESK_STATE. With FAKE_RUSTDESK_DENY=1 it answers
like a non-admin RustDesk.
"""

import json
import os
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if os.environ.get("FAKE_RUSTDESK_DENY") == "1":
        sys.stdout.write("Installation and administrative privileges required!\n")
        return 0
    state_file = Path(os.environ["FAKE_RUSTDESK_STATE"])
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    if argv[0] != "--option":
        return 2
    if len(argv) == 3:
        state[argv[1]] = argv[2]
        state_file.write_text(json.dumps(state), encoding="utf-8")
    else:
        sys.stdout.write(state.get(argv[1], "") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
