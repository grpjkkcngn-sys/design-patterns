from __future__ import annotations

from typing import Tuple

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import FEATURE_ORDER, TARGET_COLUMN


def split_dataset(
    data: pd.DataFrame,
    test_size: float = 0.30,
    val_test_ratio: float = 0.50,
    random_state: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.Series]:
    """Розділення даних на train / validation / test у пропорції 70/15/15."""
    X = data[FEATURE_ORDER].copy()
    y = data[TARGET_COLUMN].astype(float).copy()

    X_train, X_tmp, y_train, y_tmp = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_tmp, y_tmp, test_size=val_test_ratio, random_state=random_state
    )
    return X_train, X_val, X_test, y_train, y_val, y_test
