from __future__ import annotations

from codex_status_orb.utils.paths import app_data_dir


def manual_exit_flag() -> str:
    return str(app_data_dir() / "manual-exit.flag")


def mark_manual_exit() -> None:
    path = app_data_dir() / "manual-exit.flag"
    path.write_text("manual exit until next Codex session\n", encoding="utf-8")


def clear_manual_exit() -> None:
    path = app_data_dir() / "manual-exit.flag"
    if path.exists():
        path.unlink()


def is_manual_exit_marked() -> bool:
    return (app_data_dir() / "manual-exit.flag").exists()
