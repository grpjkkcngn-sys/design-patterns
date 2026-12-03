from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from src.config import DERIVED_FEATURES, FEATURE_ORDER, Settings, settings as default_settings
from src.data.loader import load_ames_data
from src.data.split import split_dataset
from src.evaluation.metrics import compute_metrics
from src.evaluation.plots import save_evaluation_plots
from src.features.selector import build_selector
from src.models.factory import ModelFactory
from src.preprocessing.engineer import FeatureEngineer
from src.preprocessing.preprocess import build_preprocessor
from src.repository.local import LocalModelRepository
from src.scaling.scalers import ScalerFactory


def build_pipeline(
    model_name: str,
    scaler_name: str = "none",
    model_params: Optional[Dict[str, Any]] = None,
    rare_min_freq: float = 0.01,
    selected_k: Optional[Any] = 15,
) -> Pipeline:
    """Збирає повний конвеєр: ознаки -> обробка -> відбір -> масштабування -> модель."""
    scaler_strategy = ScalerFactory.create(scaler_name)
    model_strategy = ModelFactory.create(model_name, **(model_params or {}))

    return Pipeline([
        ("features", FeatureEngineer()),
        ("preprocessor", build_preprocessor(rare_min_freq=rare_min_freq)),
        ("selector", build_selector(k=selected_k)),
        ("scaler", scaler_strategy.build()),
        ("model", model_strategy.build()),
    ])


def build_feature_schema(X_train: pd.DataFrame, rare_min_freq: float = 0.01) -> Dict[str, Any]:
    """Формує схему вхідних ознак і допустимих категорій за навчальною вибіркою."""
    counts = X_train["Neighborhood"].dropna().astype(str).value_counts(normalize=True)
    frequent_neighborhoods = sorted(counts[counts >= rare_min_freq].index.tolist())
    if "Other" not in frequent_neighborhoods:
        frequent_neighborhoods.append("Other")

    return {
        "feature_order": list(FEATURE_ORDER),
        "categorical_values": {
            "KitchenQual": ["Ex", "Gd", "TA", "Fa", "Po"],
            "CentralAir": ["Y", "N"],
            "Neighborhood": frequent_neighborhoods,
        },
        "derived_features": list(DERIVED_FEATURES),
    }


def compare_candidates(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_val: pd.DataFrame,
    y_val: pd.Series,
    cfg: Settings,
) -> List[Dict[str, Any]]:
    """Навчає та порівнює Dummy, Ridge і RandomForest на валідаційній підмножині."""
    candidates = [
        ("dummy", "none", {"strategy": "median"}),
        ("ridge", "standard", {"alpha": 10.0}),
        ("ridge", "minmax", {"alpha": 10.0}),
        ("random_forest", "none", {"n_estimators": 200, "max_depth": 10, "random_state": cfg.random_state}),
    ]

    results: List[Dict[str, Any]] = []
    for name, scaler, params in candidates:
        pipe = build_pipeline(
            model_name=name,
            scaler_name=scaler,
            model_params=params,
            rare_min_freq=cfg.rare_category_min_freq,
            selected_k=cfg.selected_k,
        )
        pipe.fit(X_train, y_train)
        train_m = compute_metrics(y_train, pipe.predict(X_train))
        val_m = compute_metrics(y_val, pipe.predict(X_val))
        results.append({
            "model": name,
            "scaler": scaler,
            "train": train_m,
            "val": val_m,
        })
    return results


def train_and_save(
    cfg: Settings = default_settings,
    data: Optional[pd.DataFrame] = None,
    save_plots: bool = True,
) -> Dict[str, Any]:
    """Повний цикл навчання, оцінювання та збереження артефактів моделі."""
    df = data if data is not None else load_ames_data()
    X_train, X_val, X_test, y_train, y_val, y_test = split_dataset(
        df,
        test_size=cfg.test_size,
        val_test_ratio=cfg.val_test_ratio,
        random_state=cfg.random_state,
    )

    comparison = compare_candidates(X_train, y_train, X_val, y_val, cfg)

    pipeline = build_pipeline(
        model_name=cfg.model_name,
        scaler_name=cfg.scaler_name,
        model_params=cfg.model_params,
        rare_min_freq=cfg.rare_category_min_freq,
        selected_k=cfg.selected_k,
    )
    pipeline.fit(X_train, y_train)

    metrics_train = compute_metrics(y_train, pipeline.predict(X_train))
    metrics_val = compute_metrics(y_val, pipeline.predict(X_val))
    test_pred = pipeline.predict(X_test)
    metrics_test = compute_metrics(y_test, test_pred)

    schema = build_feature_schema(X_train, rare_min_freq=cfg.rare_category_min_freq)
    metadata = {
        "version": cfg.model_version,
        "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "model": cfg.model_name,
        "scaler": cfg.scaler_name,
        "selected_features": cfg.selected_k,
        "metrics_train": metrics_train,
        "metrics_val": metrics_val,
        "metrics_test": metrics_test,
        "sklearn_version": sklearn.__version__,
    }

    repository = LocalModelRepository(cfg.artifacts_dir)
    artifact_dir = repository.save(cfg.model_version, pipeline, schema, metadata)

    if save_plots:
        save_evaluation_plots(y_test, test_pred, artifact_dir)

    return {
        "comparison": comparison,
        "metadata": metadata,
        "artifact_dir": str(artifact_dir),
    }


def main() -> None:
    report = train_and_save(default_settings)
    print("=== Порівняння моделей (validation) ===")
    for row in report["comparison"]:
        val = row["val"]
        tr = row["train"]
        print(
            f"{row['model']:14s} | scaler={row['scaler']:8s} | "
            f"val MAE={val['mae']:8.2f}, RMSE={val['rmse']:8.2f}, R2={val['r2']:.4f} | "
            f"train R2={tr['r2']:.4f}"
        )

    meta = report["metadata"]
    print("\n=== Обрана модель та підсумкові метрики (test) ===")
    print(f"Модель: {meta['model']} (scaler={meta['scaler']}, k={meta['selected_features']})")
    print(f"Validation: {meta['metrics_val']}")
    print(f"Test:       {meta['metrics_test']}")
    print(f"Артефакти збережено у: {report['artifact_dir']}")


if __name__ == "__main__":
    main()
