from .models import CityLocation
from .exceptions import CityNotFoundError, InvalidWeatherDataError
from .http_client import http_get_json

class GeocodingClient:
    """Клієнт для визначення географічних координат міста через Open-Meteo Geocoding API."""
    BASE_URL = "https://geocoding-api.open-meteo.com/v1/search"

    def find_city(self, city_name: str) -> CityLocation:
        if not city_name or not city_name.strip():
            raise CityNotFoundError("Назва міста не може бути порожньою.")

        params = {
            "name": city_name.strip(),
            "count": 1,
            "language": "uk",
            "format": "json"
        }
        data = http_get_json(self.BASE_URL, params=params, timeout=10)
        if not isinstance(data, dict):
            raise InvalidWeatherDataError("Відповідь геокодування має некоректний формат.")

        results = data.get("results")
        if not results or not isinstance(results, list):
            raise CityNotFoundError(f"Населений пункт '{city_name}' не знайдено.")

        first = results[0]
        if "latitude" not in first or "longitude" not in first:
            raise InvalidWeatherDataError("У відповіді геокодування відсутні координати latitude/longitude.")

        try:
            lat = float(first["latitude"])
            lon = float(first["longitude"])
            name = str(first.get("name", city_name))
            country = str(first.get("country", ""))
        except (TypeError, ValueError) as e:
            raise InvalidWeatherDataError("Некоректні типи даних у координатах міста.") from e

        return CityLocation(name=name, latitude=lat, longitude=lon, country=country)
