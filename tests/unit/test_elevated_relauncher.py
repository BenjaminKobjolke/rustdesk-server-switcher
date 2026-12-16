from pathlib import Path
from unittest.mock import MagicMock

from src.app_logger import AppLogger
from src.constants import ARG_LOG_FILE
from src.elevated_relauncher import ElevatedRelauncher


def test_run_passes_log_file_and_replays_child_output(tmp_path: Path) -> None:
    calls: list[tuple[list[str], bool]] = []

    def fake_elevate(executable: str, args: list[str], working_dir: Path, show_window: bool) -> int:
        calls.append((args, show_window))
        log_file = Path(args[args.index(ARG_LOG_FILE) + 1])
        log_file.write_text("Applying profile 'work' ...\nRustDesk now uses profile 'work'\n", encoding="utf-8")
        return 3

    logger = MagicMock(spec=AppLogger)
    main_script = tmp_path / "main.py"
    code = ElevatedRelauncher(logger, main_script, fake_elevate).run(["use", "work"], show_window=False)

    assert code == 3
    args, show_window = calls[0]
    assert args[0] == str(main_script)
    assert args[-2:] == ["use", "work"]
    assert show_window is False
    replayed = [c.args[0] for c in logger.info.call_args_list]
    assert "RustDesk now uses profile 'work'" in replayed
    assert not Path(args[args.index(ARG_LOG_FILE) + 1]).exists()
