from __future__ import annotations

from typing import Optional

from sklearn.ensemble import RandomForestRegressor

from src.models.base import ModelStrategy


class RandomForestModelStrategy(ModelStrategy):
    """Стратегія ансамблю дерев рішень (RandomForestRegressor)."""

    def __init__(
        self,
        n_estimators: int = 200,
        max_depth: Optional[int] = None,
        random_state: int = 42,
    ) -> None:
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state

    def build(self):
        return RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            random_state=self.random_state,
        )
