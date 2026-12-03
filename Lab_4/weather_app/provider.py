from abc import ABC, abstractmethod
from .models import CityLocation, WeatherReport
from .adapter import WeatherAdapter
from .http_client import http_get_json

class IForecastProvider(ABC):
    """Спільний інтерфейс компонента отримання прогнозу (для Provider та Decorator)."""
    @abstractmethod
    def get_forecast(self, location: CityLocation) -> WeatherReport:
        pass

class ForecastProvider(IForecastProvider):
    """Базовий компонент, що виконує HTTP-запит до Open-Meteo Forecast API та використовує WeatherAdapter."""
    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, adapter: WeatherAdapter = None):
        self.adapter = adapter or WeatherAdapter()
        self.http_requests_count = 0

    def get_forecast(self, location: CityLocation) -> WeatherReport:
        params = {
            "latitude": location.latitude,
            "longitude": location.longitude,
            "hourly": "temperature_2m,precipitation_probability",
            "forecast_days": 1,
            "timezone": "auto"
        }
        self.http_requests_count += 1
        raw_json = http_get_json(self.BASE_URL, params=params, timeout=10)
        return self.adapter.normalize(raw_json, location)
