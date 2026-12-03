from __future__ import annotations

from typing import Any, Dict, Type

from src.models.base import ModelStrategy
from src.models.dummy import DummyModelStrategy
from src.models.forest import RandomForestModelStrategy
from src.models.ridge import RidgeModelStrategy


# Pattern: Factory
class ModelFactory:
    """Фабрика створення стратегії моделі за її іменем із конфігурації."""

    _registry: Dict[str, Type[ModelStrategy]] = {
        "dummy": DummyModelStrategy,
        "ridge": RidgeModelStrategy,
        "random_forest": RandomForestModelStrategy,
    }

    @classmethod
    def register(cls, name: str, strategy_cls: Type[ModelStrategy]) -> None:
        cls._registry[name] = strategy_cls

    @classmethod
    def create(cls, name: str, **params: Any) -> ModelStrategy:
        key = name.lower()
        if key not in cls._registry:
            raise ValueError(f"Unknown model strategy: '{name}'")
        return cls._registry[key](**params)
