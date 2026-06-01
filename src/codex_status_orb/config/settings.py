from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from codex_status_orb.utils.paths import settings_file


DEFAULT_COLORS = {
    "idle": "#65D6FF",
    "running": "#FFD166",
    "success": "#58E089",
    "failed": "#FF5C7A",
    "unknown": "#F4F7FB",
    "offline": "#6D7480",
}


@dataclass(slots=True)
class OrbSettings:
    codex_process_names: list[str] = field(default_factory=lambda: ["Codex.exe", "codex.exe"])
    codex_window_title_keywords: list[str] = field(default_factory=lambda: ["Codex"])
    codex_executable_path: str = ""
    detection_interval_seconds: float = 3.0
    always_on_top: bool = True
    translucent_effects: bool = True
    show_usage: bool = True
    enable_ui_automation: bool = False
    enable_ocr: bool = False
    close_with_codex: bool = True
    launch_at_login: bool = False
    orb_width: int = 78
    orb_height: int = 198
    theme: str = "traffic-light"
    status_colors: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_COLORS))
    window_x: int | None = None
    window_y: int | None = None
    logs_path: str = ""
    manual_status: str = "auto"
    manual_usage_text: str = ""
    usage_dashboard_url: str = "https://chatgpt.com/codex/cloud/settings/analytics"
    local_detection_enabled: bool = True
    log_detection_enabled: bool = True
    max_session_tail_lines: int = 220


class SettingsStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or settings_file()

    def load(self) -> OrbSettings:
        if not self.path.exists():
            return OrbSettings()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return self._from_dict(raw)
        except Exception:
            backup = self.path.with_suffix(".broken.json")
            try:
                self.path.replace(backup)
            except Exception:
                pass
            return OrbSettings()

    def save(self, settings: OrbSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(asdict(settings), ensure_ascii=False, indent=2)
        self.path.write_text(payload + "\n", encoding="utf-8")

    @staticmethod
    def _from_dict(raw: dict[str, Any]) -> OrbSettings:
        defaults = asdict(OrbSettings())
        merged = defaults | {k: v for k, v in raw.items() if k in defaults}
        if not isinstance(merged.get("status_colors"), dict):
            merged["status_colors"] = dict(DEFAULT_COLORS)
        else:
            merged["status_colors"] = dict(DEFAULT_COLORS) | merged["status_colors"]
        return OrbSettings(**merged)
