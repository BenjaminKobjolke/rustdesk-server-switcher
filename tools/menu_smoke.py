"""Manual check: a menu must still take arrow keys after a child process used the console.

The unit tests patch show_menu, so only a person at a real terminal can see this break.
Run tools/menu_smoke.bat, pick in the first menu, watch the child output, pick in the second menu.
"""

import subprocess
import sys

from src.app_logger import AppLogger
from src.menu import show_menu


def main() -> int:
    AppLogger.configure("INFO")
    logger = AppLogger("menu_smoke")
    first = show_menu(["one", "two", "three"], "Menu 1: use the arrow keys, then Enter")
    logger.info(f"Menu 1 picked index {first}. Running a child process that shares this console ...")
    subprocess.run(["cmd", "/c", "echo child process output"], check=False)
    second = show_menu(["alpha", "beta", "gamma"], "Menu 2: arrow keys must still work here")
    logger.info(f"Menu 2 picked index {second}. Smoke test passed if the arrow keys moved the marker.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
