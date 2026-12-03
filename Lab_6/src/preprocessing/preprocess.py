from __future__ import annotations

from typing import Set

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.config import (
    DERIVED_FEATURES,
    NUMERIC_MEDIAN_FEATURES,
    NUMERIC_ZERO_FEATURES,
)


class RareCategoryGrouper(BaseEstimator, TransformerMixin):
    """Об'єднує рідкісні категорії (частка < min_freq у train) в 'Other'."""

    def __init__(self, min_freq: float = 0.01, other_label: str = "Other") -> None:
        self.min_freq = min_freq
        self.other_label = other_label
        self.frequent_categories_: Set[str] = set()

    def fit(self, X, y=None):
        values = np.asarray(X, dtype=object).ravel()
        unique, counts = np.unique(values, return_counts=True)
        total = len(values)
        self.frequent_categories_ = {
            str(cat) for cat, cnt in zip(unique, counts) if (cnt / total) >= self.min_freq
        }
        return self

    def transform(self, X):
        values = np.asarray(X, dtype=object).ravel()
        grouped = np.array(
            [str(v) if str(v) in self.frequent_categories_ else self.other_label for v in values],
            dtype=object,
        )
        return grouped.reshape(-1, 1)


def build_preprocessor(rare_min_freq: float = 0.01) -> ColumnTransformer:
    """Формує конвеєр попередньої обробки числових та категоріальних ознак."""
    zero_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value=0.0)),
    ])

    median_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
    ])

    neighborhood_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("rare_grouper", RareCategoryGrouper(min_freq=rare_min_freq)),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    other_cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    return ColumnTransformer([
        ("num_zero", zero_pipe, NUMERIC_ZERO_FEATURES),
        ("num_median", median_pipe, NUMERIC_MEDIAN_FEATURES + DERIVED_FEATURES),
        ("cat_neighborhood", neighborhood_pipe, ["Neighborhood"]),
        ("cat_other", other_cat_pipe, ["KitchenQual", "CentralAir"]),
    ])
