from __future__ import annotations

import os
from pathlib import Path

APP_DIR_NAME = "Codex Status Orb"


def roaming_dir() -> Path:
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / APP_DIR_NAME
    return Path.home() / "AppData" / "Roaming" / APP_DIR_NAME


def app_data_dir() -> Path:
    path = roaming_dir()
    path.mkdir(parents=True, exist_ok=True)
    return path


def settings_file() -> Path:
    return app_data_dir() / "settings.json"


def logs_dir() -> Path:
    path = app_data_dir() / "logs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def default_codex_home() -> Path:
    return Path.home() / ".codex"


def local_openai_codex_dir() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "OpenAI" / "Codex"
    return Path.home() / "AppData" / "Local" / "OpenAI" / "Codex"
