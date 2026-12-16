"""Application error types. main.py handles every AppError in one place."""


class AppError(Exception):
    """Expected failure with a message meant for the user."""


class ProfileError(AppError):
    """The profiles file is missing, invalid, or has no matching profile."""


class RustDeskError(AppError):
    """RustDesk could not be read or did not accept the new settings."""


class ElevationError(AppError):
    """Relaunching with administrator rights failed or was cancelled."""
