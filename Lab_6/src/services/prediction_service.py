from __future__ import annotations

import math
from typing import Any, Dict, List

import pandas as pd

from src.repository.local import LocalModelRepository


# Pattern: Facade
class PredictionService:
    """Фасад прогнозування: приховує роботу з pandas, scikit-learn та репозиторієм."""

    def __init__(self, repository: LocalModelRepository, version: str = "v1") -> None:
        self._pipeline, self._schema, self._meta = repository.load(version)
        self.version = version

    def predict_one(self, payload: Dict[str, Any]) -> float:
        frame = pd.DataFrame([payload])[self._schema["feature_order"]]
        value = float(self._pipeline.predict(frame)[0])
        if not math.isfinite(value):
            raise ValueError("Model produced a non-finite prediction")
        return value

    def predict_batch(self, payloads: List[Dict[str, Any]]) -> List[float]:
        frame = pd.DataFrame(payloads)[self._schema["feature_order"]]
        predictions = [float(v) for v in self._pipeline.predict(frame)]
        if not all(math.isfinite(v) for v in predictions):
            raise ValueError("Model produced a non-finite prediction in batch")
        return predictions

    def get_model_info(self) -> Dict[str, Any]:
        return dict(self._meta)

    def get_features_schema(self) -> Dict[str, Any]:
        return dict(self._schema)
