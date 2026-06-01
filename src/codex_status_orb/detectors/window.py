from __future__ import annotations

import ctypes
from ctypes import wintypes

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.base import DetectorProvider
from codex_status_orb.models import ProviderResult, StatusKind

user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None


class WindowProvider(DetectorProvider):
    name = "window"

    def visible_codex_windows(self, settings: OrbSettings, pids: list[int] | None = None) -> list[dict[str, str | int]]:
        if user32 is None:
            return []
        pid_filter = set(pids or [])
        keywords = [k.lower() for k in settings.codex_window_title_keywords if k]
        results: list[dict[str, str | int]] = []

        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def callback(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buff = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buff, length + 1)
            title = buff.value
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid_filter and int(pid.value) not in pid_filter:
                return True
            if keywords and not any(k in title.lower() for k in keywords):
                return True
            results.append({"hwnd": int(hwnd), "pid": int(pid.value), "title": title})
            return True

        user32.EnumWindows(enum_proc(callback), 0)
        return results

    def focus_first_codex_window(self, settings: OrbSettings, pids: list[int] | None = None) -> bool:
        windows = self.visible_codex_windows(settings, pids)
        if not windows or user32 is None:
            return False
        hwnd = int(windows[0]["hwnd"])
        user32.ShowWindow(hwnd, 9)
        return bool(user32.SetForegroundWindow(hwnd))

    def detect(self, settings: OrbSettings) -> ProviderResult:
        windows = self.visible_codex_windows(settings)
        if not windows:
            return ProviderResult(
                status=None,
                message="未检测到 Codex 主窗口",
                source=self.name,
                confidence=0.2,
                details={"windows": []},
            )
        return ProviderResult(
            status=StatusKind.IDLE,
            message="Codex 主窗口已打开",
            source=self.name,
            confidence=0.75,
            details={"windows": windows[:5]},
        )
