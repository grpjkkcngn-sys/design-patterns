import time
from typing import Dict, Tuple
from .models import CityLocation, WeatherReport
from .provider import IForecastProvider

class ForecastCacheDecorator(IForecastProvider):
    """
    Шаблон Decorator: додає кешування з обмеженим терміном дії (TTL)
    до будь-якого IForecastProvider без зміни його внутрішньої реалізації.
    """
    def __init__(self, provider: IForecastProvider, ttl_seconds: int = 600, time_func=time.time):
        self._provider = provider
        self.ttl_seconds = ttl_seconds
        self._time_func = time_func
        self._cache: Dict[Tuple[float, float], Tuple[float, WeatherReport]] = {}
        self.cache_hits = 0
        self.cache_misses = 0

    def _make_key(self, location: CityLocation) -> Tuple[float, float]:
        return (round(location.latitude, 4), round(location.longitude, 4))

    def get_forecast(self, location: CityLocation) -> WeatherReport:
        key = self._make_key(location)
        now = self._time_func()

        if key in self._cache:
            saved_time, cached_report = self._cache[key]
            if (now - saved_time) < self.ttl_seconds:
                self.cache_hits += 1
                return cached_report

        self.cache_misses += 1
        fresh_report = self._provider.get_forecast(location)
        self._cache[key] = (now, fresh_report)
        return fresh_report

    @property
    def http_requests_count(self) -> int:
        return getattr(self._provider, "http_requests_count", self.cache_misses)
