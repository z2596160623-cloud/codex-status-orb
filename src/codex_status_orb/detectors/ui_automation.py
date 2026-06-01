from __future__ import annotations

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult


class UiAutomationProvider(DetectorProvider):
    name = "ui-automation"

    def detect(self, settings: OrbSettings) -> ProviderResult:
        if not settings.enable_ui_automation:
            return ProviderResult(None, "UI 自动化检测未启用", self.name, 0.0)
        try:
            import pywinauto  # noqa: F401
        except Exception:
            return ProviderResult(None, "pywinauto 未安装", self.name, 0.0)
        return ProviderResult(None, "UI 自动化检测接口已预留", self.name, 0.05)
