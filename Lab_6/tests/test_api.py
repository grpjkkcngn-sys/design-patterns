import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from src.api.app import app
from src.api.deps import get_optional_service
from src.config import Settings
from src.models.base import ModelStrategy
from src.models.factory import ModelFactory
from src.pipeline.trainer import train_and_save
from src.preprocessing.engineer import add_features
from src.repository.local import LocalModelRepository
from src.scaling.scalers import ScalerFactory, ScalerStrategy
from src.services.prediction_service import PredictionService


def make_sample_dataset(n_rows: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    neighborhoods = ["CollgCr", "NAmes", "OldTown", "Edwards", "Somerst"]
    kitchen_quals = ["Ex", "Gd", "TA", "Fa", "Po"]
    central_airs = ["Y", "N"]

    overall_qual = rng.integers(3, 10, size=n_rows)
    gr_liv_area = rng.integers(800, 2800, size=n_rows).astype(float)
    first_flr_sf = rng.integers(600, 1800, size=n_rows).astype(float)
    total_bsmt_sf = rng.integers(0, 1500, size=n_rows).astype(float)
    garage_cars = rng.integers(0, 4, size=n_rows).astype(float)
    year_built = rng.integers(1950, 2009, size=n_rows)
    yr_sold = rng.integers(2006, 2011, size=n_rows)
    full_bath = rng.integers(1, 4, size=n_rows)
    tot_rms = rng.integers(4, 11, size=n_rows)
    neighborhood = rng.choice(neighborhoods, size=n_rows)
    kitchen_qual = rng.choice(kitchen_quals, size=n_rows)
    central_air = rng.choice(central_airs, size=n_rows, p=[0.85, 0.15])

    # Додаємо пропуски та одну рідкісну категорію для перевірки обробки
    total_bsmt_sf[0] = np.nan
    garage_cars[1] = np.nan
    neighborhood = neighborhood.astype(object)
    neighborhood[0] = "TinyRareDistrict"

    sale_price = (
        30000
        + overall_qual * 15000
        + gr_liv_area * 55
        + np.nan_to_num(total_bsmt_sf, nan=0.0) * 25
        + np.nan_to_num(garage_cars, nan=0.0) * 8000
        + (year_built - 1950) * 400
        + rng.normal(0, 5000, size=n_rows)
    )

    return pd.DataFrame({
        "OverallQual": overall_qual,
        "GrLivArea": gr_liv_area,
        "FirstFlrSF": first_flr_sf,
        "TotalBsmtSF": total_bsmt_sf,
        "GarageCars": garage_cars,
        "YearBuilt": year_built,
        "YrSold": yr_sold,
        "FullBath": full_bath,
        "TotRmsAbvGrd": tot_rms,
        "Neighborhood": neighborhood,
        "KitchenQual": kitchen_qual,
        "CentralAir": central_air,
        "SalePrice": sale_price,
    })


VALID_HOUSE_PAYLOAD = {
    "OverallQual": 7,
    "GrLivArea": 1710,
    "FirstFlrSF": 856,
    "TotalBsmtSF": 856,
    "GarageCars": 2,
    "YearBuilt": 2003,
    "YrSold": 2008,
    "FullBath": 2,
    "TotRmsAbvGrd": 8,
    "Neighborhood": "CollgCr",
    "KitchenQual": "Gd",
    "CentralAir": "Y",
}


class TestPipelineAndPatterns(unittest.TestCase):
    def test_add_features_creates_derived_columns(self) -> None:
        df = pd.DataFrame([VALID_HOUSE_PAYLOAD])
        enriched = add_features(df)
        self.assertEqual(enriched.loc[0, "TotalSF"], 1712.0)
        self.assertEqual(enriched.loc[0, "HouseAge"], 5)

    def test_factories_support_known_and_custom_strategies(self) -> None:
        self.assertIsInstance(ModelFactory.create("ridge", alpha=5.0), ModelStrategy)
        self.assertIsInstance(ScalerFactory.create("standard"), ScalerStrategy)

        class CustomModel(ModelStrategy):
            def build(self):
                return None

        class CustomScaler(ScalerStrategy):
            def build(self):
                return "passthrough"

        ModelFactory.register("custom_test_model", CustomModel)
        ScalerFactory.register("custom_test_scaler", CustomScaler)
        try:
            self.assertIsInstance(ModelFactory.create("custom_test_model"), CustomModel)
            self.assertIsInstance(ScalerFactory.create("custom_test_scaler"), CustomScaler)
        finally:
            ModelFactory._registry.pop("custom_test_model", None)
            ScalerFactory._registry.pop("custom_test_scaler", None)

        with self.assertRaises(ValueError):
            ModelFactory.create("nonexistent_model")
        with self.assertRaises(ValueError):
            ScalerFactory.create("nonexistent_scaler")

    def test_train_save_and_reload_consistent_predictions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg = Settings(
                random_state=42,
                selected_k=10,
                model_name="ridge",
                scaler_name="standard",
                model_params={"alpha": 10.0},
                artifacts_dir=Path(tmp_dir),
                model_version="v1",
            )
            data = make_sample_dataset(120)
            result = train_and_save(cfg, data=data, save_plots=True)

            art_dir = Path(result["artifact_dir"])
            self.assertTrue((art_dir / "model.joblib").exists())
            self.assertTrue((art_dir / "feature_schema.json").exists())
            self.assertTrue((art_dir / "metadata.json").exists())
            self.assertTrue((art_dir / "pred_vs_actual.png").exists())
            self.assertTrue((art_dir / "residuals_hist.png").exists())

            repo = LocalModelRepository(Path(tmp_dir))
            service = PredictionService(repo, version="v1")
            pred1 = service.predict_one(VALID_HOUSE_PAYLOAD)
            pred2 = service.predict_one(VALID_HOUSE_PAYLOAD)
            self.assertEqual(pred1, pred2)
            self.assertGreater(pred1, 0)


class TestFastAPIEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cfg = Settings(
            random_state=42,
            selected_k=10,
            model_name="random_forest",
            scaler_name="none",
            model_params={"n_estimators": 30, "max_depth": 8, "random_state": 42},
            artifacts_dir=Path(cls._tmp_dir.name),
            model_version="v1",
        )
        train_and_save(cfg, data=make_sample_dataset(120), save_plots=False)
        cls.service = PredictionService(LocalModelRepository(Path(cls._tmp_dir.name)), version="v1")

    @classmethod
    def tearDownClass(cls) -> None:
        app.dependency_overrides.clear()
        cls._tmp_dir.cleanup()

    def setUp(self) -> None:
        app.dependency_overrides[get_optional_service] = lambda: self.service
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_home_page_returns_html_form(self) -> None:
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/html", resp.headers["content-type"])
        self.assertIn("predict-form", resp.text)

    def test_health_model_info_and_features(self) -> None:
        health_resp = self.client.get("/health")
        self.assertEqual(health_resp.status_code, 200)
        self.assertEqual(health_resp.json(), {"status": "ok", "model_loaded": True})

        info_resp = self.client.get("/model/info")
        self.assertEqual(info_resp.status_code, 200)
        self.assertEqual(info_resp.json()["version"], "v1")
        self.assertIn("mae", info_resp.json()["metrics_val"])

        feat_resp = self.client.get("/features")
        self.assertEqual(feat_resp.status_code, 200)
        self.assertEqual(len(feat_resp.json()["feature_order"]), 12)

    def test_predict_valid_request_returns_200_and_positive_number(self) -> None:
        resp = self.client.post("/predict", json=VALID_HOUSE_PAYLOAD)
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertGreater(body["prediction"], 0)
        self.assertTrue(math.isfinite(body["prediction"]))
        self.assertEqual(body["currency"], "USD")
        self.assertEqual(body["model_version"], "v1")

    def test_predict_missing_required_field_returns_422(self) -> None:
        payload = dict(VALID_HOUSE_PAYLOAD)
        del payload["OverallQual"]
        resp = self.client.post("/predict", json=payload)
        self.assertEqual(resp.status_code, 422)

    def test_predict_negative_area_returns_422(self) -> None:
        payload = dict(VALID_HOUSE_PAYLOAD)
        payload["GrLivArea"] = -150
        resp = self.client.post("/predict", json=payload)
        self.assertEqual(resp.status_code, 422)

    def test_two_identical_requests_return_same_prediction(self) -> None:
        resp1 = self.client.post("/predict", json=VALID_HOUSE_PAYLOAD)
        resp2 = self.client.post("/predict", json=VALID_HOUSE_PAYLOAD)
        self.assertEqual(resp1.status_code, 200)
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(resp1.json()["prediction"], resp2.json()["prediction"])

    def test_unknown_neighborhood_does_not_fail(self) -> None:
        payload = dict(VALID_HOUSE_PAYLOAD)
        payload["Neighborhood"] = "BrandNewUnknownNeighborhood"
        resp = self.client.post("/predict", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertGreater(resp.json()["prediction"], 0)

    def test_predict_batch_valid_and_limit_exceeded(self) -> None:
        resp = self.client.post("/predict/batch", json={"items": [VALID_HOUSE_PAYLOAD, VALID_HOUSE_PAYLOAD]})
        self.assertEqual(resp.status_code, 200)
        preds = resp.json()["predictions"]
        self.assertEqual(len(preds), 2)
        self.assertEqual(preds[0], preds[1])

        too_many = self.client.post("/predict/batch", json={"items": [VALID_HOUSE_PAYLOAD] * 101})
        self.assertEqual(too_many.status_code, 422)

    def test_missing_model_returns_503(self) -> None:
        app.dependency_overrides[get_optional_service] = lambda: None
        health_resp = self.client.get("/health")
        self.assertEqual(health_resp.status_code, 200)
        self.assertEqual(health_resp.json(), {"status": "degraded", "model_loaded": False})

        pred_resp = self.client.post("/predict", json=VALID_HOUSE_PAYLOAD)
        self.assertEqual(pred_resp.status_code, 503)


if __name__ == "__main__":
    unittest.main()
