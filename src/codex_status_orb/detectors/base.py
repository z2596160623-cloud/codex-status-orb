from __future__ import annotations

from abc import ABC, abstractmethod

from codex_status_orb.config import OrbSettings
from codex_status_orb.models import ProviderResult


class DetectorProvider(ABC):
    name: str

    @abstractmethod
    def detect(self, settings: OrbSettings) -> ProviderResult:
        raise NotImplementedError
