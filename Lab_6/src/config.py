from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "config.yaml"

TARGET_COLUMN = "SalePrice"

NUMERIC_ZERO_FEATURES: List[str] = [
    "TotalBsmtSF",
    "GarageCars",
]

NUMERIC_MEDIAN_FEATURES: List[str] = [
    "OverallQual",
    "GrLivArea",
    "FirstFlrSF",
    "YearBuilt",
    "YrSold",
    "FullBath",
    "TotRmsAbvGrd",
]

DERIVED_FEATURES: List[str] = [
    "TotalSF",
    "HouseAge",
]

CATEGORICAL_FEATURES: List[str] = [
    "Neighborhood",
    "KitchenQual",
    "CentralAir",
]

FEATURE_ORDER: List[str] = [
    "OverallQual",
    "GrLivArea",
    "FirstFlrSF",
    "TotalBsmtSF",
    "GarageCars",
    "YearBuilt",
    "YrSold",
    "FullBath",
    "TotRmsAbvGrd",
    "Neighborhood",
    "KitchenQual",
    "CentralAir",
]


@dataclass
class Settings:
    random_state: int = 42
    test_size: float = 0.30
    val_test_ratio: float = 0.50
    rare_category_min_freq: float = 0.01
    selected_k: Optional[Union[int, str]] = 15
    model_name: str = "random_forest"
    scaler_name: str = "none"
    model_params: Dict[str, Any] = field(default_factory=dict)
    artifacts_dir: Path = PROJECT_ROOT / "artifacts"
    model_version: str = "v1"


def load_settings(config_path: Path = DEFAULT_CONFIG_PATH) -> Settings:
    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    split_cfg = raw.get("split", {})
    prep_cfg = raw.get("preprocessing", {})
    feat_cfg = raw.get("features", {})
    model_cfg = raw.get("model", {})
    art_cfg = raw.get("artifacts", {})

    artifacts_dir = Path(art_cfg.get("dir", "artifacts"))
    if not artifacts_dir.is_absolute():
        artifacts_dir = PROJECT_ROOT / artifacts_dir

    return Settings(
        random_state=int(raw.get("random_state", 42)),
        test_size=float(split_cfg.get("test_size", 0.30)),
        val_test_ratio=float(split_cfg.get("val_test_ratio", 0.50)),
        rare_category_min_freq=float(prep_cfg.get("rare_category_min_freq", 0.01)),
        selected_k=feat_cfg.get("selected_k", 15),
        model_name=str(model_cfg.get("name", "random_forest")),
        scaler_name=str(model_cfg.get("scaler", "none")),
        model_params=dict(model_cfg.get("params", {})),
        artifacts_dir=artifacts_dir,
        model_version=str(art_cfg.get("version", "v1")),
    )


settings = load_settings()
