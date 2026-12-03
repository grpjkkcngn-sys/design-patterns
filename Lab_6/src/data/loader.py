from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
from sklearn.datasets import fetch_openml

from src.config import CATEGORICAL_FEATURES, FEATURE_ORDER, TARGET_COLUMN


def load_ames_data(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Завантаження набору Ames Housing із CSV або OpenML з базовим очищенням назв."""
    if csv_path is not None:
        data = pd.read_csv(csv_path)
    else:
        data = fetch_openml(name="house_prices", as_frame=True).frame

    data = data.rename(columns={"1stFlrSF": "FirstFlrSF"})
    if "Id" in data.columns:
        data = data.drop(columns=["Id"])

    selected_columns = FEATURE_ORDER + [TARGET_COLUMN]
    data = data[selected_columns].copy()

    numeric_cols = [col for col in FEATURE_ORDER if col not in CATEGORICAL_FEATURES]
    for col in numeric_cols + [TARGET_COLUMN]:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    for col in CATEGORICAL_FEATURES:
        data[col] = data[col].astype("object")

    return data.dropna(subset=[TARGET_COLUMN]).reset_index(drop=True)
