from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse

from src.api.deps import get_optional_service, get_service
from src.api.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    FeaturesResponse,
    HealthResponse,
    HouseFeatures,
    ModelInfoResponse,
    PredictionResponse,
)
from src.services.prediction_service import PredictionService

app = FastAPI(title="Ames Housing Price Prediction API", version="1.0.0")
INDEX_HTML_PATH = Path(__file__).resolve().parent / "templates" / "index.html"


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return HTMLResponse(INDEX_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health", response_model=HealthResponse)
def health(service: Optional[PredictionService] = Depends(get_optional_service)) -> HealthResponse:
    loaded = service is not None
    return HealthResponse(status="ok" if loaded else "degraded", model_loaded=loaded)


@app.get("/model/info", response_model=ModelInfoResponse)
def model_info(service: PredictionService = Depends(get_service)) -> ModelInfoResponse:
    info = service.get_model_info()
    return ModelInfoResponse(
        version=info["version"],
        model=info["model"],
        scaler=info["scaler"],
        metrics_val=info["metrics_val"],
        metrics_test=info["metrics_test"],
        sklearn_version=info["sklearn_version"],
    )


@app.get("/features", response_model=FeaturesResponse)
def features(service: PredictionService = Depends(get_service)) -> FeaturesResponse:
    schema = service.get_features_schema()
    return FeaturesResponse(
        feature_order=schema["feature_order"],
        categorical_values=schema["categorical_values"],
        derived_features=schema["derived_features"],
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(
    payload: HouseFeatures,
    service: PredictionService = Depends(get_service),
) -> PredictionResponse:
    value = service.predict_one(payload.model_dump())
    return PredictionResponse(
        prediction=round(value, 2),
        model_version=service.version,
    )


@app.post("/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(
    payload: BatchPredictionRequest,
    service: PredictionService = Depends(get_service),
) -> BatchPredictionResponse:
    values = service.predict_batch([item.model_dump() for item in payload.items])
    return BatchPredictionResponse(
        predictions=[round(v, 2) for v in values],
        model_version=service.version,
    )
