from __future__ import annotations

import logging

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.detectors.local_session import LocalSessionProvider
from codex_status_orb.detectors.logs import LogProvider
from codex_status_orb.detectors.ocr import OcrProvider
from codex_status_orb.detectors.process import ProcessProvider
from codex_status_orb.detectors.ui_automation import UiAutomationProvider
from codex_status_orb.detectors.window import WindowProvider
from codex_status_orb.models import DetectionSnapshot, ProviderResult, StatusKind
from codex_status_orb.services.usage import UsageService

LOG = logging.getLogger(__name__)


class DetectorManager:
    def __init__(self, providers: list[DetectorProvider] | None = None) -> None:
        self.providers = providers or [
            ProcessProvider(),
            WindowProvider(),
            LogProvider(),
            LocalSessionProvider(),
            UiAutomationProvider(),
            OcrProvider(),
        ]
        self.usage_service = UsageService()

    def detect(self, settings: OrbSettings) -> DetectionSnapshot:
        results: list[ProviderResult] = []
        for provider in self.providers:
            try:
                results.append(provider.detect(settings))
            except Exception as exc:
                LOG.exception("provider %s failed", provider.name)
                results.append(ProviderResult(None, f"{provider.name} 检测异常: {exc}", provider.name, 0.0))

        process_result = next((r for r in results if r.source == "process"), None)
        if process_result and process_result.status == StatusKind.OFFLINE:
            return DetectionSnapshot(
                status=StatusKind.OFFLINE,
                message=process_result.message,
                source=process_result.source,
                codex_running=False,
                confidence=process_result.confidence,
                usage=self.usage_service.snapshot(settings),
                details={"providers": [self._compact(r) for r in results]},
            )

        manual = self._manual_override(settings)
        if manual is not None:
            return DetectionSnapshot(
                status=manual,
                message=f"手动状态：{manual.value}",
                source="manual",
                codex_running=True,
                confidence=1.0,
                usage=self.usage_service.snapshot(settings),
            )

        chosen = self._choose_result(results)
        if chosen is None:
            chosen = ProviderResult(StatusKind.IDLE, "Codex 已打开但无明确任务状态", "fallback", 0.35)
        return DetectionSnapshot(
            status=chosen.status or StatusKind.IDLE,
            message=chosen.message,
            source=chosen.source,
            codex_running=True,
            confidence=chosen.confidence,
            usage=self.usage_service.snapshot(settings),
            details={"providers": [self._compact(r) for r in results]},
        )

    @staticmethod
    def _manual_override(settings: OrbSettings) -> StatusKind | None:
        if settings.manual_status == "auto":
            return None
        try:
            return StatusKind(settings.manual_status)
        except ValueError:
            return None

    @staticmethod
    def _choose_result(results: list[ProviderResult]) -> ProviderResult | None:
        priority = [StatusKind.RUNNING, StatusKind.FAILED, StatusKind.SUCCESS, StatusKind.IDLE]
        candidates = [r for r in results if r.status is not None]
        for status in priority:
            matching = [r for r in candidates if r.status == status]
            if matching:
                return max(matching, key=lambda r: r.confidence)
        return None

    @staticmethod
    def _compact(result: ProviderResult) -> dict:
        return {
            "source": result.source,
            "status": result.status.value if result.status else None,
            "message": result.message,
            "confidence": result.confidence,
        }
