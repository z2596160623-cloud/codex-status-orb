from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from time import time
from typing import Any


class StatusKind(str, Enum):
    OFFLINE = "offline"
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    UNKNOWN = "unknown"


STATUS_LABELS = {
    StatusKind.OFFLINE: "Codex 未运行",
    StatusKind.IDLE: "Codex 空闲",
    StatusKind.RUNNING: "Codex 正在执行任务",
    StatusKind.SUCCESS: "最近一次任务完成",
    StatusKind.FAILED: "最近一次任务失败或异常",
    StatusKind.UNKNOWN: "状态未知",
}


@dataclass(slots=True)
class UsageSnapshot:
    available: bool = False
    text: str = "额度读取不可用"
    source: str = "unavailable"
    updated_at: float = field(default_factory=time)
    opens_url: str = "https://chatgpt.com/codex/cloud/settings/analytics"


@dataclass(slots=True)
class DetectionSnapshot:
    status: StatusKind
    message: str
    source: str
    codex_running: bool
    confidence: float = 0.0
    usage: UsageSnapshot = field(default_factory=UsageSnapshot)
    details: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time)


@dataclass(slots=True)
class ProviderResult:
    status: StatusKind | None
    message: str
    source: str
    confidence: float
    details: dict[str, Any] = field(default_factory=dict)


MANUAL_STATUS_LABELS = {
    "auto": "自动检测",
    StatusKind.RUNNING.value: "手动：运行中",
    StatusKind.SUCCESS.value: "手动：成功",
    StatusKind.FAILED.value: "手动：失败",
    StatusKind.IDLE.value: "手动：空闲",
}
