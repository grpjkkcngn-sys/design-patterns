from datetime import datetime
from .models import CityLocation, HourlyForecast, WeatherReport
from .exceptions import InvalidWeatherDataError

class WeatherAdapter:
    """
    Шаблон Adapter: перетворює сиру JSON-відповідь Open-Meteo
    (temperature_2m, precipitation_probability, time) на внутрішню модель WeatherReport.
    """
    @staticmethod
    def normalize(raw_json: dict, location: CityLocation) -> WeatherReport:
        if not isinstance(raw_json, dict) or "hourly" not in raw_json:
            raise InvalidWeatherDataError("Відповідь сервісу не містить обов'язкового блоку 'hourly'.")

        hourly = raw_json["hourly"]
        if not isinstance(hourly, dict):
            raise InvalidWeatherDataError("Поле 'hourly' повинно бути словником.")

        required_fields = ("time", "temperature_2m", "precipitation_probability")
        for field_name in required_fields:
            if field_name not in hourly:
                raise InvalidWeatherDataError(f"У відповіді відсутнє необхідне поле '{field_name}'.")
            if not isinstance(hourly[field_name], list):
                raise InvalidWeatherDataError(f"Поле '{field_name}' повинно бути списком.")

        times = hourly["time"]
        temps = hourly["temperature_2m"]
        probs = hourly["precipitation_probability"]

        if not (len(times) == len(temps) == len(probs)):
            raise InvalidWeatherDataError("Довжини масивів time, temperature_2m та precipitation_probability не збігаються.")

        if len(times) == 0:
            raise InvalidWeatherDataError("Масиви прогнозу порожні.")

        intervals = []
        for t_str, temp, prob in zip(times, temps, probs):
            if temp is None or prob is None or not isinstance(t_str, str):
                raise InvalidWeatherDataError("Некоректні або порожні значення всередині масивів прогнозу.")
            try:
                intervals.append(
                    HourlyForecast(
                        forecast_time=str(t_str),
                        temperature_c=float(temp),
                        precipitation_probability=int(prob)
                    )
                )
            except (ValueError, TypeError) as e:
                raise InvalidWeatherDataError("Помилка перетворення типів температури або опадів.") from e

        retrieved_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        return WeatherReport(
            location=location,
            retrieved_at=retrieved_at,
            intervals=intervals,
            source="Open-Meteo"
        )
