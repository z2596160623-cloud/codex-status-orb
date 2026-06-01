from __future__ import annotations

import logging
from dataclasses import dataclass

import psutil

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult, StatusKind

LOG = logging.getLogger(__name__)


@dataclass(slots=True)
class CodexProcessInfo:
    pid: int
    name: str
    exe: str
    cmdline: list[str]


class ProcessProvider(DetectorProvider):
    name = "process"

    def find_processes(self, settings: OrbSettings) -> list[CodexProcessInfo]:
        wanted = {name.lower() for name in settings.codex_process_names}
        found: list[CodexProcessInfo] = []
        for proc in psutil.process_iter(["pid", "name", "exe", "cmdline"]):
            try:
                name = proc.info.get("name") or ""
                if name.lower() not in wanted:
                    continue
                found.append(
                    CodexProcessInfo(
                        pid=int(proc.info["pid"]),
                        name=name,
                        exe=proc.info.get("exe") or "",
                        cmdline=list(proc.info.get("cmdline") or []),
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            except Exception as exc:
                LOG.debug("process scan failed for %s: %s", proc, exc)
        return found

    def detect(self, settings: OrbSettings) -> ProviderResult:
        found = self.find_processes(settings)
        if not found:
            return ProviderResult(
                status=StatusKind.OFFLINE,
                message="未检测到 Codex 进程",
                source=self.name,
                confidence=1.0,
                details={"process_count": 0},
            )
        app_processes = [p for p in found if p.name.lower() == "codex.exe" and "--type=" not in " ".join(p.cmdline)]
        return ProviderResult(
            status=StatusKind.IDLE,
            message=f"检测到 Codex 进程 ({len(found)})",
            source=self.name,
            confidence=0.7,
            details={
                "process_count": len(found),
                "pids": [p.pid for p in found[:20]],
                "app_pids": [p.pid for p in app_processes[:10]],
            },
        )
