from __future__ import annotations

import webbrowser

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from codex_status_orb.models import DetectionSnapshot, STATUS_LABELS


class DetailCard(QWidget):
    def __init__(self) -> None:
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(300)
        self.snapshot: DetectionSnapshot | None = None

        self.usage_label = QLabel()
        self.status_label = QLabel()
        self.message_label = QLabel()
        self.source_label = QLabel()
        self.open_usage = QPushButton("Open official Usage page")
        self.open_usage.clicked.connect(self._open_usage_page)

        self.usage_label.setObjectName("usage")
        self.source_label.setObjectName("source")
        for label in [self.usage_label, self.status_label, self.message_label, self.source_label]:
            label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)
        layout.addWidget(self.usage_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.message_label)
        layout.addWidget(self.source_label)
        layout.addWidget(self.open_usage)
        self.setStyleSheet(
            """
            QWidget {
              background: rgba(12, 15, 20, 246);
              border: 1px solid rgba(255, 255, 255, 0.14);
              border-radius: 14px;
              color: #F5F7FB;
            }
            QLabel { background: transparent; border: none; }
            QLabel#usage {
              color: #FFFFFF;
              font-size: 15px;
              font-weight: 700;
            }
            QLabel#source {
              color: #9AA7BA;
              font-size: 11px;
            }
            QPushButton {
              background: rgba(255, 255, 255, 0.08);
              color: #F5F7FB;
              border: 1px solid rgba(255, 255, 255, 0.14);
              border-radius: 7px;
              padding: 7px 10px;
            }
            QPushButton:hover {
              background: rgba(255, 255, 255, 0.14);
            }
            """
        )

    def update_snapshot(self, snapshot: DetectionSnapshot) -> None:
        self.snapshot = snapshot
        self.usage_label.setText(f"Usage: {snapshot.usage.text}")
        self.status_label.setText(f"<b>{STATUS_LABELS.get(snapshot.status, snapshot.status.value)}</b>")
        self.message_label.setText(snapshot.message)
        self.source_label.setText(f"Source: {snapshot.usage.source} / status: {snapshot.source}")

    def _open_usage_page(self) -> None:
        if self.snapshot:
            webbrowser.open(self.snapshot.usage.opens_url)
