"""CLI command names and user-facing strings. RustDesk option names live in RustDeskOption."""

CMD_MENU = "menu"
CMD_LIST = "list"
CMD_CURRENT = "current"
CMD_USE = "use"

ARG_LOG_FILE = "--log-file"

PROFILES_KEY = "profiles"
PROFILES_FILE_NAME = "profiles.json"
PROFILES_EXAMPLE_FILE_NAME = "profiles.example.json"

ADMIN_REQUIRED_MARKER = "administrative privileges required"

MENU_TITLE = "Select a RustDesk server profile (* = active)"
MENU_ACTIVE_MARK = "* "
MENU_INACTIVE_MARK = "  "
MENU_CANCEL = "Cancel"

NO_MATCHING_PROFILE = "(no matching profile)"
EMPTY_VALUE = "(empty)"

EXIT_OK = 0
EXIT_ERROR = 1
