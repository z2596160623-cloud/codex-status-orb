from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from time import time

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult, StatusKind
from codex_status_orb.utils.paths import default_codex_home

LOG = logging.getLogger(__name__)


class LogProvider(DetectorProvider):
    name = "logs"

    def detect(self, settings: OrbSettings) -> ProviderResult:
        if not settings.log_detection_enabled:
            return ProviderResult(None, "日志检测已关闭", self.name, 0.0)
        db = Path(settings.logs_path) if settings.logs_path else default_codex_home() / "logs_2.sqlite"
        if not db.exists():
            return ProviderResult(None, "未找到 Codex 日志数据库", self.name, 0.0)
        try:
            rows = self._recent_levels(db)
        except Exception as exc:
            LOG.debug("log read failed: %s", exc)
            return ProviderResult(None, "日志读取失败", self.name, 0.0, {"path": str(db)})
        if not rows:
            return ProviderResult(None, "日志无最近事件", self.name, 0.0, {"path": str(db)})
        now_ms = int(time() * 1000)
        recent_errors = [
            row
            for row in rows
            if row["level"].upper() in {"ERROR", "WARN"}
            and now_ms - self._to_epoch_ms(int(row["ts"])) < 180_000
        ]
        if recent_errors:
            return ProviderResult(
                StatusKind.FAILED,
                "Codex 最近日志出现错误或警告",
                self.name,
                0.7,
                {"path": str(db), "recent_error_count": len(recent_errors)},
            )
        return ProviderResult(None, "日志无错误", self.name, 0.2, {"path": str(db)})

    @staticmethod
    def _recent_levels(db: Path) -> list[dict[str, int | str]]:
        con = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True, timeout=0.2)
        try:
            rows = con.execute(
                "select ts, level, target from logs order by ts desc limit 50"
            ).fetchall()
        finally:
            con.close()
        return [{"ts": int(ts), "level": str(level), "target": str(target)} for ts, level, target in rows]

    @staticmethod
    def _to_epoch_ms(value: int) -> int:
        if value < 10_000_000_000:
            return value * 1000
        return value
