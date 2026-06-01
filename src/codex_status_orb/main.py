from __future__ import annotations

import argparse
import sys

from codex_status_orb.app import run_app
from codex_status_orb.watcher import run_watcher


def main() -> int:
    parser = argparse.ArgumentParser(prog="codex-status-orb")
    parser.add_argument("--watch", action="store_true", help="Run a lightweight Codex lifecycle watcher.")
    args, qt_args = parser.parse_known_args(sys.argv[1:])
    if args.watch:
        return run_watcher()
    return run_app([sys.argv[0], *qt_args])
