from __future__ import annotations

from abc import ABC, abstractmethod


# Pattern: Strategy
class ModelStrategy(ABC):
    """Абстрактна стратегія регресійної моделі."""

    @abstractmethod
    def build(self):
        pass
