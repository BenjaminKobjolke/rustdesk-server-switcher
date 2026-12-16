@echo off
echo Updating dependencies...
uv lock --upgrade
if errorlevel 1 (
    echo Lock upgrade failed.
    exit /b 1
)
uv sync --all-extras
if errorlevel 1 (
    echo Sync failed.
    exit /b 1
)
echo.
echo Running ruff check...
uv run ruff check src/ main.py tests/
if errorlevel 1 (
    echo Ruff check found issues.
    exit /b 1
)
echo.
echo Running tests...
uv run pytest tests/unit -v
if errorlevel 1 (
    echo Tests failed.
    exit /b 1
)
echo.
echo Update complete.
