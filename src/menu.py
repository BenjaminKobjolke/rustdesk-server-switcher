"""The one wrapper around `pick`. Every menu in the project goes through show_menu."""

import sys

from pick import pick

from src.errors import AppError


def _has_console() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty()


def show_menu(options: list[str], title: str, indicator: str = ">", default_index: int = 0) -> int:
    """Show an arrow-key menu; return the selected index. Ctrl-C exits."""
    if not _has_console():
        # Without a console the menu would wait for a key that never comes.
        raise AppError("The menu needs an interactive terminal. Use 'list', 'current' or 'use <name>' instead.")
    try:
        _, index = pick(
            options=options,
            title=title,
            indicator=indicator,
            default_index=default_index,
            backend="blessed",  # never the curses default: it stops reading arrow keys after a child process
        )
    except KeyboardInterrupt:
        sys.exit(1)
    return int(index)
