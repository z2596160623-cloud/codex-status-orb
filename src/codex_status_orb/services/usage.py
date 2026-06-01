from __future__ import annotations

from codex_status_orb.config import OrbSettings
from codex_status_orb.models import UsageSnapshot


class UsageService:
    def snapshot(self, settings: OrbSettings) -> UsageSnapshot:
        if not settings.show_usage:
            return UsageSnapshot(available=False, text="Usage hidden", source="disabled")
        manual = settings.manual_usage_text.strip()
        if manual:
            return UsageSnapshot(
                available=True,
                text=manual,
                source="manual",
                opens_url=settings.usage_dashboard_url,
            )
        return UsageSnapshot(
            available=False,
            text="Usage unavailable",
            source="unavailable",
            opens_url=settings.usage_dashboard_url,
        )
