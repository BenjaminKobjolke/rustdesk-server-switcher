@echo off
echo Installing dependencies...
uv sync --all-extras
if errorlevel 1 (
    echo Installation failed.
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
echo Installation complete.
