@echo off
REM Starts the RustDesk server switcher. No arguments opens the profile menu.
uv run --project "%~dp0." python "%~dp0main.py" %*
exit /b %ERRORLEVEL%
