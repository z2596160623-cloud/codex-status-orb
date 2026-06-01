from __future__ import annotations

import json
import logging
from collections import deque
from pathlib import Path
from time import time

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult, StatusKind
from codex_status_orb.utils.paths import default_codex_home

LOG = logging.getLogger(__name__)

FAILED_WORDS = ("error", "failed", "failure", "exception", "rate_limit", "quota", "limit")
RUNNING_TYPES = ("function_call", "web_search_call", "computer_call", "tool_call")
SUCCESS_TYPES = ("function_call_output", "message")


class LocalSessionProvider(DetectorProvider):
    name = "local-session"

    def detect(self, settings: OrbSettings) -> ProviderResult:
        if not settings.local_detection_enabled:
            return ProviderResult(None, "本地会话检测已关闭", self.name, 0.0)
        latest = self._latest_session()
        if latest is None:
            return ProviderResult(None, "未找到 Codex 本地会话", self.name, 0.0)
        try:
            events = list(self._tail_jsonl(latest, settings.max_session_tail_lines))
        except Exception as exc:
            LOG.debug("session read failed: %s", exc)
            return ProviderResult(None, "会话读取失败", self.name, 0.0, {"path": str(latest)})
        if not events:
            return ProviderResult(None, "会话为空", self.name, 0.0, {"path": str(latest)})

        structural = [self._structural_event(event) for event in events]
        recent = structural[-40:]
        joined = " ".join(
            str(value).lower()
            for event in recent
            for value in event.values()
            if isinstance(value, str)
        )
        age_seconds = max(0.0, time() - latest.stat().st_mtime)

        if any(word in joined for word in FAILED_WORDS):
            return ProviderResult(
                StatusKind.FAILED,
                "检测到最近会话包含失败/异常信号",
                self.name,
                0.72,
                {"session": str(latest), "age_seconds": age_seconds},
            )

        last = recent[-1]
        payload_type = str(last.get("payload_type") or last.get("item_type") or "").lower()
        status = str(last.get("status") or "").lower()

        if age_seconds < 90 and (payload_type in RUNNING_TYPES or status in {"in_progress", "queued"}):
            return ProviderResult(
                StatusKind.RUNNING,
                "最近会话正在产生工具调用或任务事件",
                self.name,
                0.68,
                {"session": str(latest), "age_seconds": age_seconds},
            )
        if payload_type in SUCCESS_TYPES or status == "completed":
            return ProviderResult(
                StatusKind.SUCCESS,
                "最近会话事件已完成",
                self.name,
                0.55,
                {"session": str(latest), "age_seconds": age_seconds},
            )
        return ProviderResult(
            None,
            "本地会话无明确状态",
            self.name,
            0.1,
            {"session": str(latest), "age_seconds": age_seconds},
        )

    @staticmethod
    def _latest_session() -> Path | None:
        root = default_codex_home() / "sessions"
        if not root.exists():
            return None
        files = root.rglob("*.jsonl")
        return max(files, key=lambda p: p.stat().st_mtime, default=None)

    @staticmethod
    def _tail_jsonl(path: Path, max_lines: int):
        lines: deque[str] = deque(maxlen=max(20, max_lines))
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.strip():
                    lines.append(line)
        for line in lines:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue

    @staticmethod
    def _structural_event(event: dict) -> dict[str, str]:
        payload = event.get("payload") or {}
        if not isinstance(payload, dict):
            payload = {}
        return {
            "type": str(event.get("type") or ""),
            "payload_type": str(payload.get("type") or ""),
            "item_type": str((payload.get("item") or {}).get("type") if isinstance(payload.get("item"), dict) else ""),
            "status": str(payload.get("status") or ""),
            "name": str(payload.get("name") or ""),
            "action": str(payload.get("action") or ""),
            "event_type": str(payload.get("event_type") or ""),
        }
