from __future__ import annotations

from typing import Dict, List, Literal

from pydantic import BaseModel, Field


class HouseFeatures(BaseModel):
    OverallQual: int = Field(ge=1, le=10)
    GrLivArea: float = Field(gt=0)
    FirstFlrSF: float = Field(ge=0)
    TotalBsmtSF: float = Field(ge=0)
    GarageCars: float = Field(ge=0)
    YearBuilt: int = Field(ge=1800, le=2010)
    YrSold: int = Field(ge=2006, le=2010)
    FullBath: int = Field(ge=0)
    TotRmsAbvGrd: int = Field(ge=0)
    Neighborhood: str
    KitchenQual: Literal["Ex", "Gd", "TA", "Fa", "Po"]
    CentralAir: Literal["Y", "N"]


class PredictionResponse(BaseModel):
    prediction: float
    currency: str = "USD"
    model_version: str


class BatchPredictionRequest(BaseModel):
    items: List[HouseFeatures] = Field(min_length=1, max_length=100)


class BatchPredictionResponse(BaseModel):
    predictions: List[float]
    currency: str = "USD"
    model_version: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class ModelInfoResponse(BaseModel):
    version: str
    model: str
    scaler: str
    metrics_val: Dict[str, float]
    metrics_test: Dict[str, float]
    sklearn_version: str


class FeaturesResponse(BaseModel):
    feature_order: List[str]
    categorical_values: Dict[str, List[str]]
    derived_features: List[str]
