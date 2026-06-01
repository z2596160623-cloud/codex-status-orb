from __future__ import annotations

from copy import deepcopy

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from codex_status_orb.config import OrbSettings
from codex_status_orb.services.startup import StartupService


class SettingsDialog(QDialog):
    def __init__(self, settings: OrbSettings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Codex Status Orb 设置")
        self.setMinimumWidth(560)
        self.settings = deepcopy(settings)
        self.startup = StartupService()

        self.process_names = QLineEdit(", ".join(self.settings.codex_process_names))
        self.window_keywords = QLineEdit(", ".join(self.settings.codex_window_title_keywords))
        self.codex_path = QLineEdit(self.settings.codex_executable_path)
        self.interval = QDoubleSpinBox()
        self.interval.setRange(1.0, 30.0)
        self.interval.setSingleStep(0.5)
        self.interval.setValue(self.settings.detection_interval_seconds)

        self.always_on_top = QCheckBox()
        self.always_on_top.setChecked(self.settings.always_on_top)
        self.translucent = QCheckBox()
        self.translucent.setChecked(self.settings.translucent_effects)
        self.show_usage = QCheckBox()
        self.show_usage.setChecked(self.settings.show_usage)
        self.ui_automation = QCheckBox()
        self.ui_automation.setChecked(self.settings.enable_ui_automation)
        self.ocr = QCheckBox()
        self.ocr.setChecked(self.settings.enable_ocr)
        self.close_with_codex = QCheckBox()
        self.close_with_codex.setChecked(self.settings.close_with_codex)
        self.launch_at_login = QCheckBox()
        self.launch_at_login.setChecked(self.startup.is_enabled() or self.settings.launch_at_login)
        self.local_detection = QCheckBox()
        self.local_detection.setChecked(self.settings.local_detection_enabled)
        self.log_detection = QCheckBox()
        self.log_detection.setChecked(self.settings.log_detection_enabled)

        self.width = QSpinBox()
        self.width.setRange(150, 480)
        self.width.setValue(self.settings.orb_width)
        self.height = QSpinBox()
        self.height.setRange(38, 110)
        self.height.setValue(self.settings.orb_height)

        self.theme = QComboBox()
        self.theme.addItems(["midnight-glass", "light-frost"])
        self.theme.setCurrentText(self.settings.theme)
        self.manual_usage = QLineEdit(self.settings.manual_usage_text)
        self.dashboard_url = QLineEdit(self.settings.usage_dashboard_url)
        self.logs_path = QLineEdit(self.settings.logs_path)
        self.colors = QLineEdit(self._colors_to_text(self.settings.status_colors))

        form = QFormLayout()
        form.addRow("Codex 进程名", self.process_names)
        form.addRow("窗口标题关键词", self.window_keywords)
        form.addRow("Codex 可执行文件", self.codex_path)
        form.addRow("检测间隔（秒）", self.interval)
        form.addRow("开机自启", self.launch_at_login)
        form.addRow("永远置顶", self.always_on_top)
        form.addRow("透明效果", self.translucent)
        form.addRow("显示额度", self.show_usage)
        form.addRow("启用本地会话检测", self.local_detection)
        form.addRow("启用日志检测", self.log_detection)
        form.addRow("启用 UI 自动化检测", self.ui_automation)
        form.addRow("启用 OCR 检测", self.ocr)
        form.addRow("随 Codex 关闭自动退出", self.close_with_codex)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("宽"))
        size_row.addWidget(self.width)
        size_row.addWidget(QLabel("高"))
        size_row.addWidget(self.height)
        form.addRow("悬浮窗大小", size_row)
        form.addRow("主题风格", self.theme)
        form.addRow("手动额度/刷新时间", self.manual_usage)
        form.addRow("Usage 页面 URL", self.dashboard_url)
        form.addRow("Codex 日志数据库路径", self.logs_path)
        form.addRow("状态颜色", self.colors)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        reset_button = QPushButton("恢复自动状态")
        reset_button.clicked.connect(lambda: setattr(self.settings, "manual_status", "auto"))
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(reset_button)
        layout.addWidget(buttons)

    def accept(self) -> None:
        self.settings.codex_process_names = self._split(self.process_names.text())
        self.settings.codex_window_title_keywords = self._split(self.window_keywords.text())
        self.settings.codex_executable_path = self.codex_path.text().strip()
        self.settings.detection_interval_seconds = float(self.interval.value())
        self.settings.always_on_top = self.always_on_top.isChecked()
        self.settings.translucent_effects = self.translucent.isChecked()
        self.settings.show_usage = self.show_usage.isChecked()
        self.settings.enable_ui_automation = self.ui_automation.isChecked()
        self.settings.enable_ocr = self.ocr.isChecked()
        self.settings.close_with_codex = self.close_with_codex.isChecked()
        self.settings.launch_at_login = self.launch_at_login.isChecked()
        self.settings.local_detection_enabled = self.local_detection.isChecked()
        self.settings.log_detection_enabled = self.log_detection.isChecked()
        self.settings.orb_width = int(self.width.value())
        self.settings.orb_height = int(self.height.value())
        self.settings.theme = self.theme.currentText()
        self.settings.manual_usage_text = self.manual_usage.text().strip()
        self.settings.usage_dashboard_url = self.dashboard_url.text().strip()
        self.settings.logs_path = self.logs_path.text().strip()
        parsed_colors = self._colors_from_text(self.colors.text())
        if parsed_colors:
            self.settings.status_colors.update(parsed_colors)
        self.startup.set_enabled(self.settings.launch_at_login)
        super().accept()

    @staticmethod
    def _split(value: str) -> list[str]:
        return [part.strip() for part in value.split(",") if part.strip()]

    @staticmethod
    def _colors_to_text(colors: dict[str, str]) -> str:
        return "; ".join(f"{key}={value}" for key, value in colors.items())

    @staticmethod
    def _colors_from_text(value: str) -> dict[str, str]:
        colors: dict[str, str] = {}
        for part in value.split(";"):
            if "=" not in part:
                continue
            key, color = [item.strip() for item in part.split("=", 1)]
            if key and color.startswith("#") and len(color) in {4, 7, 9}:
                colors[key] = color
        return colors
