from __future__ import annotations

import logging
import subprocess
import sys
import time
from pathlib import Path

import psutil

from codex_status_orb.config import SettingsStore
from codex_status_orb.detectors.process import ProcessProvider
from codex_status_orb.services.session_control import clear_manual_exit, is_manual_exit_marked
from codex_status_orb.utils.logging import setup_logging

LOG = logging.getLogger(__name__)


def run_watcher() -> int:
    setup_logging()
    store = SettingsStore()
    provider = ProcessProvider()
    child: subprocess.Popen | None = None
    LOG.info("Codex Status Orb watcher started")

    while True:
        settings = store.load()
        codex_running = bool(provider.find_processes(settings))
        child_running = child is not None and child.poll() is None

        if not codex_running:
            clear_manual_exit()

        if codex_running and not child_running and not _orb_already_running() and not is_manual_exit_marked():
            child = _start_orb()
            LOG.info("Started orb process pid=%s", child.pid if child else None)

        if not codex_running and child_running:
            LOG.info("Codex closed; orb will exit by its own lifecycle check")

        time.sleep(max(2.0, float(settings.detection_interval_seconds)))


def _start_orb() -> subprocess.Popen | None:
    python = Path(sys.executable)
    pythonw = python.with_name("pythonw.exe")
    executable = pythonw if pythonw.exists() else python
    try:
        return subprocess.Popen(
            [str(executable), "-m", "codex_status_orb"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=str(Path.cwd()),
        )
    except Exception:
        LOG.exception("Failed to start orb process")
        return None


def _orb_already_running() -> bool:
    current_pid = psutil.Process().pid
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if proc.info["pid"] == current_pid:
                continue
            cmdline = " ".join(proc.info.get("cmdline") or [])
            if "codex_status_orb" in cmdline and "--watch" not in cmdline:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return False
