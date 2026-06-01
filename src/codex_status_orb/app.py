from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from codex_status_orb.config import SettingsStore
from codex_status_orb.detectors.manager import DetectorManager
from codex_status_orb.models import StatusKind
from codex_status_orb.services.session_control import mark_manual_exit
from codex_status_orb.services.startup import StartupService
from codex_status_orb.ui.orb_window import OrbWindow
from codex_status_orb.ui.settings_dialog import SettingsDialog
from codex_status_orb.ui.styles import APP_QSS
from codex_status_orb.utils.logging import setup_logging
from codex_status_orb.utils.paths import logs_dir

LOG = logging.getLogger(__name__)


class CodexStatusOrbApp:
    def __init__(self, qt_app: QApplication) -> None:
        self.qt_app = qt_app
        self.store = SettingsStore()
        self.settings = self.store.load()
        self.detectors = DetectorManager()
        self.startup = StartupService()
        self.window = OrbWindow(self.settings)
        self.tray = QSystemTrayIcon(self.window)
        self.timer = QTimer()
        self._wire()

    def start(self) -> int:
        self.qt_app.setStyleSheet(APP_QSS)
        self.tray.setToolTip("Codex Status Orb")
        self.tray.setIcon(OrbWindow.icon_for_status(None, self.settings))
        self.tray.activated.connect(self._tray_activated)
        self.tray.show()
        self.window.show()
        self.refresh()
        self.timer.start(int(self.settings.detection_interval_seconds * 1000))
        return self.qt_app.exec()

    def _wire(self) -> None:
        self.timer.timeout.connect(self.refresh)
        self.window.refresh_requested.connect(self.refresh)
        self.window.settings_requested.connect(self.open_settings)
        self.window.logs_requested.connect(self.open_logs)
        self.window.manual_status_requested.connect(self.set_manual_status)
        self.window.exit_requested.connect(lambda: self.quit(manual=True))
        self.window.launch_at_login_toggled.connect(self.set_launch_at_login)

    def refresh(self) -> None:
        snapshot = self.detectors.detect(self.settings)
        if snapshot.status == StatusKind.OFFLINE and self.settings.close_with_codex:
            LOG.info("Codex is not running; exiting because close_with_codex is enabled")
            self.quit(manual=False)
            return
        self.window.update_snapshot(snapshot)
        self.tray.setIcon(OrbWindow.icon_for_status(snapshot, self.settings))
        self.tray.setToolTip(f"{snapshot.message}\n{snapshot.usage.text}")

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.settings, self.window)
        if dialog.exec():
            self.settings = dialog.settings
            self.store.save(self.settings)
            self.window.apply_settings(self.settings)
            self.timer.start(int(self.settings.detection_interval_seconds * 1000))
            self.refresh()

    def set_manual_status(self, status: str) -> None:
        self.settings.manual_status = status
        self.store.save(self.settings)
        self.refresh()

    def set_launch_at_login(self, enabled: bool) -> None:
        try:
            self.startup.set_enabled(enabled)
            self.settings.launch_at_login = enabled
            self.store.save(self.settings)
        except Exception as exc:
            QMessageBox.warning(self.window, "开机自启设置失败", str(exc))

    def open_logs(self) -> None:
        path = logs_dir() / "codex-status-orb.log"
        if not path.exists():
            QMessageBox.information(self.window, "日志", f"日志尚未生成：{path}")
            return
        try:
            os.startfile(path)  # type: ignore[attr-defined]
        except Exception:
            subprocess.Popen(["notepad.exe", str(path)])

    def _tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.Trigger:
            self.window.setVisible(not self.window.isVisible())

    def quit(self, manual: bool = False) -> None:
        if manual:
            mark_manual_exit()
        self.settings.window_x = self.window.x()
        self.settings.window_y = self.window.y()
        self.store.save(self.settings)
        self.tray.hide()
        self.qt_app.quit()


def run_app(argv: list[str]) -> int:
    setup_logging()
    app = QApplication(argv)
    app.setQuitOnLastWindowClosed(False)
    controller = CodexStatusOrbApp(app)
    return controller.start()
