from __future__ import annotations

import webbrowser

from PySide6.QtCore import QPoint, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QApplication, QMenu, QWidget

from codex_status_orb.config import OrbSettings
from codex_status_orb.models import DetectionSnapshot, StatusKind
from codex_status_orb.services.codex_launcher import CodexLauncher
from codex_status_orb.ui.detail_card import DetailCard


class OrbWindow(QWidget):
    refresh_requested = Signal()
    settings_requested = Signal()
    logs_requested = Signal()
    manual_status_requested = Signal(str)
    exit_requested = Signal()
    launch_at_login_toggled = Signal(bool)

    def __init__(self, settings: OrbSettings) -> None:
        flags = Qt.Tool | Qt.FramelessWindowHint
        if settings.always_on_top:
            flags |= Qt.WindowStaysOnTopHint
        super().__init__(None, flags)
        self.settings = settings
        self.snapshot: DetectionSnapshot | None = None
        self.drag_offset: QPoint | None = None
        self.drag_start: QPoint | None = None
        self.detail_card = DetailCard()
        self.launcher = CodexLauncher()
        self.setAttribute(Qt.WA_TranslucentBackground, settings.translucent_effects)
        self.setMouseTracking(True)
        self.setFixedSize(settings.orb_width, settings.orb_height)
        self._restore_position()

        self.pulse = 0
        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self._tick_pulse)
        self.pulse_timer.start(70)

    def apply_settings(self, settings: OrbSettings) -> None:
        self.settings = settings
        self.setFixedSize(settings.orb_width, settings.orb_height)
        self.setAttribute(Qt.WA_TranslucentBackground, settings.translucent_effects)
        self.update()

    def update_snapshot(self, snapshot: DetectionSnapshot) -> None:
        self.snapshot = snapshot
        self.detail_card.update_snapshot(snapshot)
        self.setToolTip(f"{snapshot.message}\nUsage: {snapshot.usage.text}")
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        status = self.snapshot.status if self.snapshot else StatusKind.UNKNOWN
        active_lamps = self._active_lamps(status)
        flash = self._flash_value(status)
        body = QRectF(7, 7, self.width() - 14, self.height() - 14)

        self._draw_body(painter, body, next(iter(active_lamps), None))
        centers = self._lamp_centers(body)
        colors = {
            "red": QColor("#ff3838"),
            "yellow": QColor("#ffd34f"),
            "green": QColor("#28e783"),
        }
        for name in ("red", "yellow", "green"):
            self._draw_lamp(
                painter,
                centers[name],
                min(22.0, body.width() * 0.36),
                colors[name],
                active=name in active_lamps,
                flash=flash if name in active_lamps else 0.0,
            )

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.drag_start = event.globalPosition().toPoint()
        elif event.button() == Qt.RightButton:
            self._open_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event) -> None:
        if self.drag_offset and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.launcher.focus_or_open(self.settings)

    def mouseReleaseEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.LeftButton:
            moved = False
            if self.drag_start is not None:
                moved = (event.globalPosition().toPoint() - self.drag_start).manhattanLength() > 4
            self.drag_offset = None
            self.drag_start = None
            self.settings.window_x = self.x()
            self.settings.window_y = self.y()
            if not moved:
                self._toggle_detail_card()

    def _draw_body(self, painter: QPainter, body: QRectF, active_lamp: str | None) -> None:
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 88))
        painter.drawRoundedRect(body.translated(0, 5), body.width() / 2, body.width() / 2)

        gradient = QLinearGradient(body.topLeft(), body.bottomRight())
        if self.settings.theme == "light-frost":
            gradient.setColorAt(0.0, QColor(255, 255, 255, 244))
            gradient.setColorAt(1.0, QColor(226, 231, 240, 238))
            outline = QColor(255, 255, 255, 210)
        else:
            gradient.setColorAt(0.0, QColor(49, 51, 58, 248))
            gradient.setColorAt(0.42, QColor(24, 25, 31, 248))
            gradient.setColorAt(1.0, QColor(10, 11, 15, 250))
            outline = QColor(255, 255, 255, 34)
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(outline, 1.2))
        painter.drawRoundedRect(body, body.width() / 2, body.width() / 2)

        shine = QLinearGradient(body.topLeft(), body.topRight())
        shine.setColorAt(0.0, QColor(255, 255, 255, 42))
        shine.setColorAt(0.52, QColor(255, 255, 255, 8))
        shine.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(shine))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(body.adjusted(8, 9, -body.width() * 0.58, -9), 18, 18)

        if active_lamp:
            edge = {"red": "#ff3838", "yellow": "#ffd34f", "green": "#28e783"}[active_lamp]
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(edge), 1.05))
            painter.drawRoundedRect(body.adjusted(2, 2, -2, -2), body.width() / 2, body.width() / 2)

    def _draw_lamp(
        self,
        painter: QPainter,
        center: QPoint,
        radius: float,
        color: QColor,
        active: bool,
        flash: float,
    ) -> None:
        cx = float(center.x())
        cy = float(center.y())
        alpha = 235 if active else 34

        if active:
            glow_alpha = int(70 + flash * 130)
            glow = QRadialGradient(cx, cy, radius * (2.2 + flash * 0.4))
            glow.setColorAt(0.0, QColor(color.red(), color.green(), color.blue(), glow_alpha))
            glow.setColorAt(0.44, QColor(color.red(), color.green(), color.blue(), int(glow_alpha * 0.42)))
            glow.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
            painter.setBrush(QBrush(glow))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPoint(int(cx), int(cy)), int(radius * 2.15), int(radius * 2.15))

        rim = QRectF(cx - radius - 5, cy - radius - 5, (radius + 5) * 2, (radius + 5) * 2)
        rim_gradient = QRadialGradient(cx - radius * 0.25, cy - radius * 0.35, radius * 1.55)
        rim_gradient.setColorAt(0.0, QColor(255, 255, 255, 58 if active else 24))
        rim_gradient.setColorAt(0.55, QColor(47, 50, 59, 222))
        rim_gradient.setColorAt(1.0, QColor(0, 0, 0, 185))
        painter.setBrush(QBrush(rim_gradient))
        painter.setPen(QPen(QColor(0, 0, 0, 130), 1))
        painter.drawEllipse(rim)

        glass = QRectF(cx - radius, cy - radius, radius * 2, radius * 2)
        lamp_gradient = QRadialGradient(cx - radius * 0.28, cy - radius * 0.36, radius * 1.45)
        lamp_gradient.setColorAt(0.0, QColor(255, 255, 255, 125 if active else 18))
        lamp_gradient.setColorAt(0.18, QColor(color.red(), color.green(), color.blue(), alpha))
        lamp_gradient.setColorAt(0.78, QColor(color.red(), color.green(), color.blue(), max(24, alpha - 75)))
        lamp_gradient.setColorAt(1.0, QColor(7, 8, 10, 215))
        painter.setBrush(QBrush(lamp_gradient))
        painter.setPen(QPen(QColor(255, 255, 255, 45 if active else 14), 1))
        painter.drawEllipse(glass)

        painter.setBrush(QColor(255, 255, 255, 110 if active else 16))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(cx - radius * 0.45, cy - radius * 0.58, radius * 0.7, radius * 0.38))

    def _toggle_detail_card(self) -> None:
        if self.detail_card.isVisible():
            self.detail_card.hide()
            return
        pos = self.mapToGlobal(QPoint(self.width() + 10, 4))
        screen = QApplication.primaryScreen().availableGeometry()
        if pos.x() + self.detail_card.width() > screen.right():
            pos = self.mapToGlobal(QPoint(-self.detail_card.width() - 10, 4))
        self.detail_card.move(pos)
        self.detail_card.show()

    def _open_context_menu(self, global_pos: QPoint) -> None:
        menu = QMenu(self)
        open_action = QAction("Open / Focus Codex", self)
        open_action.triggered.connect(lambda: self.launcher.focus_or_open(self.settings))
        menu.addAction(open_action)
        menu.addAction("Refresh status", self.refresh_requested.emit)
        menu.addSeparator()
        menu.addAction("Manual: running", lambda: self.manual_status_requested.emit(StatusKind.RUNNING.value))
        menu.addAction("Manual: success", lambda: self.manual_status_requested.emit(StatusKind.SUCCESS.value))
        menu.addAction("Manual: failed", lambda: self.manual_status_requested.emit(StatusKind.FAILED.value))
        menu.addAction("Back to auto", lambda: self.manual_status_requested.emit("auto"))
        menu.addSeparator()
        menu.addAction("Open Usage page", self._open_usage_page)
        menu.addAction("View logs", self.logs_requested.emit)
        menu.addAction("Settings", self.settings_requested.emit)
        menu.addAction("Hide to tray", self.hide)
        launch = QAction("Launch at login", self, checkable=True)
        launch.setChecked(self.settings.launch_at_login)
        launch.toggled.connect(self.launch_at_login_toggled.emit)
        menu.addAction(launch)
        menu.addSeparator()
        menu.addAction("Exit", self.exit_requested.emit)
        menu.exec(global_pos)

    def _open_usage_page(self) -> None:
        url = self.settings.usage_dashboard_url or "https://chatgpt.com/codex/cloud/settings/analytics"
        webbrowser.open(url)

    def _tick_pulse(self) -> None:
        self.pulse = (self.pulse + 1) % 48
        self.update()

    def _restore_position(self) -> None:
        if self.settings.window_x is not None and self.settings.window_y is not None:
            self.move(self.settings.window_x, self.settings.window_y)
            return
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 34, screen.top() + 116)

    def _lamp_centers(self, body: QRectF) -> dict[str, QPoint]:
        center_x = int(self.width() / 2)
        top = body.top() + 33
        gap = (body.height() - 66) / 2
        return {
            "red": QPoint(center_x, int(top)),
            "yellow": QPoint(center_x, int(top + gap)),
            "green": QPoint(center_x, int(top + gap * 2)),
        }

    def _active_lamps(self, status: StatusKind) -> set[str]:
        if status == StatusKind.RUNNING:
            return {"yellow"}
        if status == StatusKind.FAILED:
            return {"red"} if self.pulse % 24 < 12 else {"yellow"}
        if status == StatusKind.SUCCESS:
            return {"green"}
        return set()

    def _flash_value(self, status: StatusKind) -> float:
        if status not in {StatusKind.RUNNING, StatusKind.FAILED}:
            return 0.0
        phase = self.pulse % 24
        return 1.0 - abs(phase - 12) / 12

    @staticmethod
    def icon_for_status(snapshot: DetectionSnapshot | None, settings: OrbSettings) -> QIcon:
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        status = snapshot.status if snapshot else StatusKind.UNKNOWN
        active = {
            StatusKind.FAILED: "red",
            StatusKind.RUNNING: "yellow",
            StatusKind.SUCCESS: "green",
        }.get(status)
        colors = {"red": "#ff3838", "yellow": "#ffd34f", "green": "#28e783"}
        painter.setBrush(QColor(24, 25, 30, 245))
        painter.setPen(QPen(QColor(255, 255, 255, 42), 1))
        painter.drawRoundedRect(QRectF(18, 4, 28, 56), 14, 14)
        for index, name in enumerate(("red", "yellow", "green")):
            color = QColor(colors[name])
            color.setAlpha(240 if name == active else 48)
            painter.setBrush(color)
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPoint(32, 16 + index * 16), 6, 6)
        painter.end()
        return QIcon(pixmap)
