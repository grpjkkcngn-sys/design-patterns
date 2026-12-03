from dataclasses import dataclass, field
from typing import List

@dataclass(frozen=True)
class CityLocation:
    name: str
    latitude: float
    longitude: float
    country: str = ""

@dataclass(frozen=True)
class HourlyForecast:
    forecast_time: str
    temperature_c: float
    precipitation_probability: int

@dataclass
class WeatherReport:
    location: CityLocation
    retrieved_at: str
    intervals: List[HourlyForecast] = field(default_factory=list)
    source: str = "Open-Meteo"
