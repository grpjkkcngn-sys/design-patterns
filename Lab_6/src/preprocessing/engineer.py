from __future__ import annotations

import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


from src.config import NUMERIC_MEDIAN_FEATURES, NUMERIC_ZERO_FEATURES


def add_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Приводить числові ознаки до float та додає похідні ознаки TotalSF і HouseAge."""
    result = frame.copy()
    for col in NUMERIC_ZERO_FEATURES + NUMERIC_MEDIAN_FEATURES:
        result[col] = pd.to_numeric(result[col], errors="coerce").astype(float)
    result["TotalSF"] = result["TotalBsmtSF"].fillna(0.0) + result["FirstFlrSF"].fillna(0.0)
    result["HouseAge"] = result["YrSold"] - result["YearBuilt"]
    return result


class FeatureEngineer(BaseEstimator, TransformerMixin):
    """Крок конвеєра для обчислення нових ознак без витоку даних."""

    def fit(self, X: pd.DataFrame, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        return add_features(X)
