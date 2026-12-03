from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Type

from sklearn.preprocessing import MinMaxScaler, StandardScaler


# Pattern: Strategy
class ScalerStrategy(ABC):
    """Абстрактна стратегія масштабування ознак."""

    @abstractmethod
    def build(self):
        pass


class StandardScalerStrategy(ScalerStrategy):
    def build(self):
        return StandardScaler()


class MinMaxScalerStrategy(ScalerStrategy):
    def build(self):
        return MinMaxScaler()


class NoScalerStrategy(ScalerStrategy):
    def build(self):
        return "passthrough"


# Pattern: Factory
class ScalerFactory:
    """Фабрика створення стратегії масштабування за назвою з конфігурації."""

    _registry: Dict[str, Type[ScalerStrategy]] = {
        "standard": StandardScalerStrategy,
        "minmax": MinMaxScalerStrategy,
        "none": NoScalerStrategy,
    }

    @classmethod
    def register(cls, name: str, strategy_cls: Type[ScalerStrategy]) -> None:
        cls._registry[name] = strategy_cls

    @classmethod
    def create(cls, name: str) -> ScalerStrategy:
        key = name.lower()
        if key not in cls._registry:
            raise ValueError(f"Unknown scaler strategy: '{name}'")
        return cls._registry[key]()
