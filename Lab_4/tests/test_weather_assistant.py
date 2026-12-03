import os
import tempfile
import unittest
from weather_app.models import CityLocation
from weather_app.adapter import WeatherAdapter
from weather_app.provider import IForecastProvider
from weather_app.decorator import ForecastCacheDecorator
from weather_app.history import WeatherHistory
from weather_app.facade import WeatherFacade
from weather_app.strategies import (
    WalkPlanningStrategy,
    ClothingSelectionStrategy,
    RainPreparationStrategy
)
from weather_app.exceptions import (
    CityNotFoundError,
    InvalidWeatherDataError,
    ExternalServiceError
)

class StubGeocoder:
    def find_city(self, city_name: str) -> CityLocation:
        if city_name.lower() == "unknown":
            raise CityNotFoundError(f"City '{city_name}' not found")
        if city_name.lower() == "kyiv":
            return CityLocation("Kyiv", 50.45, 30.52, "Ukraine")
        return CityLocation("Lviv", 49.84, 24.03, "Ukraine")

class StubForecastProvider(IForecastProvider):
    def __init__(self):
        self.http_requests_count = 0

    def get_forecast(self, location: CityLocation):
        self.http_requests_count += 1
        raw_json = {
            "hourly": {
                "time": ["2026-11-05T12:00", "2026-11-05T13:00", "2026-11-05T14:00"],
                "temperature_2m": [14.0, 15.0, 16.0],
                "precipitation_probability": [10, 20, 15]
            }
        }
        return WeatherAdapter.normalize(raw_json, location)

class TestWeatherAssistant(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.temp_db.close()
        self.current_time = 1000.0
        self.stub_provider = StubForecastProvider()
        self.cached_provider = ForecastCacheDecorator(
            self.stub_provider,
            ttl_seconds=600,
            time_func=lambda: self.current_time
        )
        self.history = WeatherHistory(db_path=self.temp_db.name)
        self.facade = WeatherFacade(
            geocoder=StubGeocoder(),
            forecast_provider=self.cached_provider,
            history=self.history
        )

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)

    def test_adapter_normalizes_valid_json_and_rejects_invalid(self):
        loc = CityLocation("Lviv", 49.84, 24.03, "Ukraine")
        valid_json = {
            "hourly": {
                "time": ["2026-11-05T12:00", "2026-11-05T13:00"],
                "temperature_2m": [12.1, 12.8],
                "precipitation_probability": [65, 75]
            }
        }
        report = WeatherAdapter.normalize(valid_json, loc)
        self.assertEqual(len(report.intervals), 2)
        self.assertAlmostEqual(report.intervals[0].temperature_c, 12.1)

        with self.assertRaises(InvalidWeatherDataError):
            WeatherAdapter.normalize({"hourly": {"time": ["12:00"]}}, loc)

    def test_decorator_ttl_caching_and_coordinate_isolation(self):
        # Перший запит для Львова -> звернення до провайдера
        self.facade.get_weather("Lviv")
        self.assertEqual(self.stub_provider.http_requests_count, 1)
        self.assertEqual(self.cached_provider.cache_hits, 0)

        # Повторний запит у межах TTL -> береться з кешу
        self.current_time += 300
        self.facade.get_weather("Lviv")
        self.assertEqual(self.stub_provider.http_requests_count, 1)
        self.assertEqual(self.cached_provider.cache_hits, 1)

        # Запит для інших координат (Київ) -> не змішується, робить новий запит
        self.facade.get_weather("Kyiv")
        self.assertEqual(self.stub_provider.http_requests_count, 2)

        # Після завершення TTL для Львова -> новий запит
        self.current_time += 400
        self.facade.get_weather("Lviv")
        self.assertEqual(self.stub_provider.http_requests_count, 3)

    def test_strategies_produce_distinct_recommendations(self):
        report = self.facade.get_weather("Lviv")
        walk_rec = WalkPlanningStrategy().recommend(report)
        cloth_rec = ClothingSelectionStrategy().recommend(report)
        rain_rec = RainPreparationStrategy().recommend(report)

        self.assertIn("[Прогулянка]", walk_rec)
        self.assertIn("[Одяг]", cloth_rec)
        self.assertIn("[Опади]", rain_rec)
        self.assertNotEqual(walk_rec, cloth_rec)

    def test_sqlite_history_persistence_and_city_filter(self):
        self.facade.get_weather("Lviv")
        self.facade.get_weather("Kyiv")

        # Новий об'єкт історії читає той самий файл БД
        new_history = WeatherHistory(db_path=self.temp_db.name)
        all_rows = new_history.get_recent(limit=10)
        self.assertEqual(len(all_rows), 6)  # по 3 інтервали на кожне місто

        lviv_rows = new_history.get_by_city("Lviv")
        self.assertEqual(len(lviv_rows), 3)
        self.assertEqual(lviv_rows[0]["city"], "Lviv")

    def test_error_handling_unknown_city(self):
        with self.assertRaises(CityNotFoundError):
            self.facade.get_weather("unknown")
