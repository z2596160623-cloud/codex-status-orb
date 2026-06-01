from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from codex_status_orb.utils.paths import logs_dir


def setup_logging() -> None:
    log_path = logs_dir() / "codex-status-orb.log"
    root = logging.getLogger()
    if root.handlers:
        return
    root.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(formatter)
    root.addHandler(handler)
