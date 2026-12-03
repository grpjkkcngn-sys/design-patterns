from __future__ import annotations

from functools import lru_cache
from typing import Optional

from fastapi import Depends, HTTPException

from src.config import settings
from src.repository.local import LocalModelRepository
from src.services.prediction_service import PredictionService


@lru_cache(maxsize=1)
def _load_cached_service() -> PredictionService:
    return PredictionService(
        LocalModelRepository(settings.artifacts_dir),
        settings.model_version,
    )


def get_optional_service() -> Optional[PredictionService]:
    try:
        return _load_cached_service()
    except FileNotFoundError:
        return None


def get_service(
    service: Optional[PredictionService] = Depends(get_optional_service),
) -> PredictionService:
    if service is None:
        raise HTTPException(status_code=503, detail="Model artifacts are not loaded")
    return service
