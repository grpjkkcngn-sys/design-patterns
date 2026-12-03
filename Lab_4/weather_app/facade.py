from typing import Tuple
from .models import WeatherReport
from .geocoding import GeocodingClient
from .provider import IForecastProvider, ForecastProvider
from .decorator import ForecastCacheDecorator
from .history import WeatherHistory
from .strategies import RecommendationStrategy, WalkPlanningStrategy

class WeatherFacade:
    """
    Шаблон Facade: надає єдину точку доступу для отримання прогнозу,
    координуючи геокодування, декоратор кешування, провайдер, адаптер,
    збереження історії в SQLite та застосування обраної стратегії рекомендацій.
    """
    def __init__(
        self,
        geocoder: GeocodingClient = None,
        forecast_provider: IForecastProvider = None,
        history: WeatherHistory = None,
        strategy: RecommendationStrategy = None,
        ttl_seconds: int = 600
    ):
        self.geocoder = geocoder or GeocodingClient()
        base_provider = forecast_provider or ForecastCacheDecorator(ForecastProvider(), ttl_seconds=ttl_seconds)
        self.forecast_provider = base_provider
        self.history = history or WeatherHistory()
        self.strategy = strategy or WalkPlanningStrategy()

    def set_strategy(self, strategy: RecommendationStrategy) -> None:
        self.strategy = strategy

    def get_weather(self, city_name: str) -> WeatherReport:
        location = self.geocoder.find_city(city_name)
        report = self.forecast_provider.get_forecast(location)
        self.history.save(report)
        return report

    def get_weather_with_recommendation(self, city_name: str) -> Tuple[WeatherReport, str]:
        report = self.get_weather(city_name)
        recommendation = self.strategy.recommend(report)
        return report, recommendation
