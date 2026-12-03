from __future__ import annotations

from sklearn.linear_model import Ridge

from src.models.base import ModelStrategy


class RidgeModelStrategy(ModelStrategy):
    """Стратегія лінійної регресії з L2-регуляризацією (Ridge)."""

    def __init__(self, alpha: float = 10.0) -> None:
        self.alpha = alpha

    def build(self):
        return Ridge(alpha=self.alpha)
