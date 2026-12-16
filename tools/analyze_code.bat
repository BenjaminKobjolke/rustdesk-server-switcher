@echo off
REM Lint, format check and type check. Exits non-zero on the first failing step.
pushd "%~dp0.."
echo === ruff check ===
uv run ruff check src/ main.py tests/ tools/
if errorlevel 1 goto :fail
echo === ruff format --check ===
uv run ruff format --check src/ main.py tests/ tools/
if errorlevel 1 goto :fail
echo === mypy ===
uv run mypy src main.py tests
if errorlevel 1 goto :fail
popd
echo All checks passed.
exit /b 0
:fail
popd
echo Checks failed.
exit /b 1
