from __future__ import annotations

from sklearn.dummy import DummyRegressor

from src.models.base import ModelStrategy


class DummyModelStrategy(ModelStrategy):
    """Базова стратегія, що завжди прогнозує медіану навчальної вибірки."""

    def __init__(self, strategy: str = "median") -> None:
        self.strategy = strategy

    def build(self):
        return DummyRegressor(strategy=self.strategy)
