import os
from weather_app.models import CityLocation
from weather_app.geocoding import GeocodingClient
from weather_app.adapter import WeatherAdapter
from weather_app.provider import ForecastProvider, IForecastProvider
from weather_app.decorator import ForecastCacheDecorator
from weather_app.history import WeatherHistory
from weather_app.facade import WeatherFacade
from weather_app.strategies import (
    WalkPlanningStrategy,
    ClothingSelectionStrategy,
    RainPreparationStrategy
)
from weather_app.exceptions import (
    WeatherAssistantError,
    CityNotFoundError,
    ExternalServiceError,
    InvalidWeatherDataError,
    HistoryStorageError
)

# Резервні дані на випадок запуску без доступу до Інтернету
FALLBACK_CITIES = {
    "lviv": CityLocation("Львів", 49.84, 24.03, "Україна"),
    "львів": CityLocation("Львів", 49.84, 24.03, "Україна"),
    "kyiv": CityLocation("Київ", 50.45, 30.52, "Україна"),
    "київ": CityLocation("Київ", 50.45, 30.52, "Україна"),
    "odesa": CityLocation("Одеса", 46.48, 30.72, "Україна"),
    "одеса": CityLocation("Одеса", 46.48, 30.72, "Україна"),
}

FALLBACK_JSON_BY_LAT = {
    49.84: {
        "hourly": {
            "time": ["2026-11-05T12:00", "2026-11-05T13:00", "2026-11-05T14:00", "2026-11-05T15:00"],
            "temperature_2m": [8.5, 9.2, 7.8, 5.0],
            "precipitation_probability": [70, 75, 60, 40]
        }
    },
    50.45: {
        "hourly": {
            "time": ["2026-11-05T12:00", "2026-11-05T13:00", "2026-11-05T14:00", "2026-11-05T15:00"],
            "temperature_2m": [11.0, 12.5, 13.0, 11.5],
            "precipitation_probability": [15, 20, 10, 10]
        }
    },
    46.48: {
        "hourly": {
            "time": ["2026-11-05T12:00", "2026-11-05T13:00", "2026-11-05T14:00", "2026-11-05T15:00"],
            "temperature_2m": [15.2, 16.0, 15.8, 14.0],
            "precipitation_probability": [5, 10, 5, 0]
        }
    }
}

class ResilientGeocoder(GeocodingClient):
    """Використовує реальний Open-Meteo Geocoding API, а за відсутності мережі — резервні координати."""
    def find_city(self, city_name: str) -> CityLocation:
        try:
            return super().find_city(city_name)
        except ExternalServiceError:
            key = city_name.strip().lower()
            if key in FALLBACK_CITIES:
                return FALLBACK_CITIES[key]
            raise CityNotFoundError(f"Населений пункт '{city_name}' не знайдено.")

class ResilientForecastProvider(ForecastProvider):
    """Використовує реальний Open-Meteo Forecast API, а за відсутності мережі — тестовий JSON."""
    def get_forecast(self, location: CityLocation):
        try:
            return super().get_forecast(location)
        except ExternalServiceError:
            raw = FALLBACK_JSON_BY_LAT.get(round(location.latitude, 2), FALLBACK_JSON_BY_LAT[49.84])
            return self.adapter.normalize(raw, location)

def display_report(report, max_intervals: int = 3):
    loc = report.location
    print(f"Місто: {loc.name} ({loc.country}) | Координати: ({loc.latitude:.2f}, {loc.longitude:.2f})")
    count = min(max_intervals, len(report.intervals))
    for idx in range(count):
        item = report.intervals[idx]
        print(f"  [{idx+1}] Час: {item.forecast_time} | Температура: {item.temperature_c:.1f}°C | Опади: {item.precipitation_probability}%")

def main():
    db_file = "weather_history.db"
    if os.path.exists(db_file):
        os.remove(db_file)

    simulated_time = [1000.0]
    base_provider = ResilientForecastProvider()
    cache_decorator = ForecastCacheDecorator(base_provider, ttl_seconds=600, time_func=lambda: simulated_time[0])
    history = WeatherHistory(db_path=db_file, max_intervals_to_save=3)
    facade = WeatherFacade(
        geocoder=ResilientGeocoder(),
        forecast_provider=cache_decorator,
        history=history,
        strategy=WalkPlanningStrategy()
    )

    print("==================================================================")
    print(" ЕКСПЕРИМЕНТ 1: Отримання прогнозу для трьох населених пунктів")
    print("==================================================================")
    for city in ["Lviv", "Kyiv", "Odesa"]:
        report = facade.get_weather(city)
        display_report(report, max_intervals=3)
        print()

    print("==================================================================")
    print(" ЕКСПЕРИМЕНТ 2: Порівняння трьох стратегій (шаблон Strategy)")
    print("==================================================================")
    lviv_report = facade.get_weather("Lviv")
    strategies = [
        WalkPlanningStrategy(),
        ClothingSelectionStrategy(),
        RainPreparationStrategy()
    ]
    for strat in strategies:
        facade.set_strategy(strat)
        print(" ->", facade.strategy.recommend(lviv_report))
    print()

    print("==================================================================")
    print(" ЕКСПЕРИМЕНТ 3: Перевірка кешування з TTL (шаблон Decorator)")
    print("==================================================================")
    print(f"Фактичних HTTP-запитів до тесту: {base_provider.http_requests_count} | Cache hits: {cache_decorator.cache_hits}")
    # Повторний запит у межах TTL (10 хвилин = 600 с)
    simulated_time[0] += 120  # минуло лише 2 хвилини
    facade.get_weather("Lviv")
    print(f"Після повторного запиту (через 2 хв, у межах TTL):")
    print(f" -> Фактичних HTTP-запитів: {base_provider.http_requests_count} | Cache hits: {cache_decorator.cache_hits}")

    # Запит після завершення TTL
    simulated_time[0] += 700  # минуло ще понад 11 хвилин (TTL завершився)
    facade.get_weather("Lviv")
    print(f"Після завершення TTL (через 13 хв):")
    print(f" -> Фактичних HTTP-запитів: {base_provider.http_requests_count} | Cache hits: {cache_decorator.cache_hits}\n")

    print("==================================================================")
    print(" ЕКСПЕРИМЕНТ 4: Перевірка збереження історії в SQLite")
    print("==================================================================")
    # Створюємо новий екземпляр WeatherHistory, імітуючи повторний запуск програми
    reopened_history = WeatherHistory(db_path=db_file)
    recent_records = reopened_history.get_recent(limit=5)
    print(f"Останні записи в БД '{db_file}' (загалом показано {len(recent_records)}):")
    for rec in recent_records[:3]:
        print(f"  ID={rec['id']} | Місто={rec['city']} | Прогноз на={rec['forecast_time']} | "
              f"Темп={rec['temperature_c']}°C | Опади={rec['precipitation_probability']}%")

    lviv_history = reopened_history.get_by_city(lviv_report.location.name, limit=3)
    print(f"Історія для міста '{lviv_report.location.name}': знайдено {len(lviv_history)} записів.\n")

    print("==================================================================")
    print(" ЕКСПЕРИМЕНТ 5: Оброблення помилок")
    print("==================================================================")
    # 1. Неіснуюче місто
    try:
        facade.get_weather("NonExistentCityXYZ999")
    except CityNotFoundError as e:
        print(f"[Оброблено CityNotFoundError]: {e}")

    # 2. Некоректна структура JSON у відповіді (Adapter)
    try:
        WeatherAdapter.normalize({"wrong_key": {}}, lviv_report.location)
    except InvalidWeatherDataError as e:
        print(f"[Оброблено InvalidWeatherDataError]: {e}")

    # 3. Помилка бази даних SQLite (невалідний шлях)
    try:
        WeatherHistory(db_path="/non_existent_dir_xyz/bad.db")
    except HistoryStorageError as e:
        print(f"[Оброблено HistoryStorageError]: {e}")

if __name__ == "__main__":
    main()
