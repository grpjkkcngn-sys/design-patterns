from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple

import joblib

from src.config import settings


# Pattern: Repository
class LocalModelRepository:
    """Репозиторій збереження та завантаження артефактів моделі на локальному диску."""

    def __init__(self, base_dir: Path = settings.artifacts_dir) -> None:
        self.base_dir = Path(base_dir)

    def _version_dir(self, version: str) -> Path:
        return self.base_dir / version

    def save(
        self,
        version: str,
        pipeline: Any,
        schema: Dict[str, Any],
        metadata: Dict[str, Any],
    ) -> Path:
        target_dir = self._version_dir(version)
        target_dir.mkdir(parents=True, exist_ok=True)

        joblib.dump(pipeline, target_dir / "model.joblib", compress=3)
        with open(target_dir / "feature_schema.json", "w", encoding="utf-8") as f:
            json.dump(schema, f, indent=2, ensure_ascii=False)
        with open(target_dir / "metadata.json", "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)

        return target_dir

    def load(self, version: str) -> Tuple[Any, Dict[str, Any], Dict[str, Any]]:
        target_dir = self._version_dir(version)
        model_path = target_dir / "model.joblib"
        schema_path = target_dir / "feature_schema.json"
        meta_path = target_dir / "metadata.json"

        if not (model_path.exists() and schema_path.exists() and meta_path.exists()):
            raise FileNotFoundError(f"Artifacts for version '{version}' not found in {target_dir}")

        pipeline = joblib.load(model_path)
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        return pipeline, schema, metadata
