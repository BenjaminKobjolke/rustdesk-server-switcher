@echo off
REM Manual smoke test for the arrow-key menu (see tools\menu_smoke.py). Needs a real terminal.
pushd "%~dp0.."
uv run python tools\menu_smoke.py
set RESULT=%ERRORLEVEL%
popd
exit /b %RESULT%
