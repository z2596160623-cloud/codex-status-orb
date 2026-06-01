from __future__ import annotations

import subprocess
from pathlib import Path

from codex_status_orb.config import OrbSettings
from codex_status_orb.detectors.window import WindowProvider
from codex_status_orb.utils.paths import local_openai_codex_dir


class CodexLauncher:
    def __init__(self) -> None:
        self.window_provider = WindowProvider()

    def focus_or_open(self, settings: OrbSettings) -> bool:
        if self.window_provider.focus_first_codex_window(settings):
            return True
        exe = self._find_executable(settings)
        if not exe:
            return False
        subprocess.Popen([str(exe)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    @staticmethod
    def _find_executable(settings: OrbSettings) -> Path | None:
        if settings.codex_executable_path:
            path = Path(settings.codex_executable_path)
            if path.exists():
                return path
        local = local_openai_codex_dir() / "bin" / "codex.exe"
        if local.exists():
            return local
        windows_apps = Path("C:/Program Files/WindowsApps")
        if windows_apps.exists():
            for path in windows_apps.glob("OpenAI.Codex_*/*/Codex.exe"):
                if path.exists():
                    return path
        return None
