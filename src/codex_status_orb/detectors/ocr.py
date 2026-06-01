from __future__ import annotations

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult


class OcrProvider(DetectorProvider):
    name = "ocr"

    def detect(self, settings: OrbSettings) -> ProviderResult:
        if not settings.enable_ocr:
            return ProviderResult(None, "OCR 检测未启用", self.name, 0.0)
        try:
            import pytesseract  # noqa: F401
        except Exception:
            return ProviderResult(None, "pytesseract 未安装或未配置", self.name, 0.0)
        return ProviderResult(None, "OCR 检测接口已预留", self.name, 0.05)
