from __future__ import annotations

from codex_status_orb.models import StatusKind


def status_color(status: StatusKind, colors: dict[str, str]) -> str:
    return colors.get(status.value) or colors.get("unknown") or "#F4F7FB"


APP_QSS = """
QMenu {
  background: #151922;
  color: #F4F7FB;
  border: 1px solid rgba(255, 255, 255, 0.12);
  padding: 6px;
}
QMenu::item {
  padding: 7px 24px;
  border-radius: 4px;
}
QMenu::item:selected {
  background: rgba(101, 214, 255, 0.18);
}
QDialog {
  background: #111722;
  color: #F4F7FB;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
  background: #1A2230;
  color: #F4F7FB;
  border: 1px solid #334155;
  border-radius: 5px;
  padding: 6px;
}
QCheckBox, QLabel {
  color: #F4F7FB;
}
QPushButton {
  background: #253044;
  color: #F4F7FB;
  border: 1px solid #3B4960;
  border-radius: 5px;
  padding: 7px 12px;
}
QPushButton:hover {
  background: #31405A;
}
"""
