# Ames Housing Regression & FastAPI Service (Лабораторна робота № 6)

Повний цикл побудови моделі регресії на наборі даних **Ames Housing** та її розгортання через **FastAPI** із застосуванням патернів проєктування **Strategy**, **Factory**, **Facade** і **Repository**.

## Застосовані патерни
- **Strategy** (`src/scaling/scalers.py`, `src/models/base.py`, `dummy.py`, `ridge.py`, `forest.py`): взаємозамінні стратегії масштабування (`standard`, `minmax`, `none`) та моделей (`dummy`, `ridge`, `random_forest`).
- **Factory** (`ScalerFactory`, `ModelFactory`): створення стратегії масштабування та моделі за назвою з `configs/config.yaml` через реєстр без розгалужень `if/elif`.
- **Repository** (`src/repository/local.py` — `LocalModelRepository`): збереження й завантаження `model.joblib`, `feature_schema.json` та `metadata.json` у `artifacts/v1/`.
- **Facade** (`src/services/prediction_service.py` — `PredictionService`): єдиний інтерфейс прогнозування (`predict_one`, `predict_batch`, `get_model_info`, `get_features_schema`), який приховує роботу з `pandas` і `scikit-learn` від обробників FastAPI.

## Структура проєкту
- `configs/config.yaml` — параметри експерименту (`random_state=42`, розбиття 70/15/15, `k=15`, обрана модель).
- `notebooks/01_eda.ipynb` — розвідувальний аналіз навчальної підмножини.
- `src/data/` — завантаження (`loader.py`) та розбиття 70/15/15 (`split.py`).
- `src/preprocessing/` — створення `TotalSF`, `HouseAge` (`engineer.py`) і попередня обробка з об'єднанням рідкісних категорій (`preprocess.py`).
- `src/features/selector.py` — відбір ознак `SelectKBest(f_regression)`.
- `src/scaling/scalers.py` — стратегії та фабрика масштабування.
- `src/models/` — стратегії моделей та `ModelFactory`.
- `src/pipeline/trainer.py` — навчання, порівняння моделей, оцінювання й збереження артефактів.
- `src/evaluation/` — метрики MAE/RMSE/$R^2$ (`metrics.py`) і графіки (`plots.py`).
- `src/repository/local.py` — збереження та завантаження артефактів.
- `src/services/prediction_service.py` — фасад прогнозування.
- `src/api/` — FastAPI-застосунок (`app.py`), схеми Pydantic (`schemas.py`) і залежності `Depends` (`deps.py`).
- `tests/test_api.py` — модульні та API-тести (`unittest` + `TestClient`).

## Встановлення та запуск
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Навчання моделі та збереження артефактів у artifacts/v1/
python3 -m src.pipeline.trainer

# Запуск вебсервісу (Вебформа: http://127.0.0.1:8000/, Swagger UI: http://127.0.0.1:8000/docs)
uvicorn src.api.app:app --reload

# Запуск тестів
python3 -m unittest discover -s tests -v
```
