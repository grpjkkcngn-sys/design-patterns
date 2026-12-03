class WeatherAssistantError(Exception):
    """Базовий виняток застосунку Weather Assistant."""
    pass

class CityNotFoundError(WeatherAssistantError):
    """Виникає, коли населений пункт не знайдено."""
    pass

class ExternalServiceError(WeatherAssistantError):
    """Виникає у разі таймауту або HTTP-помилки зовнішнього сервісу."""
    pass

class InvalidWeatherDataError(WeatherAssistantError):
    """Виникає, коли структура JSON-відповіді некоректна або відсутні поля."""
    pass

class HistoryStorageError(WeatherAssistantError):
    """Виникає під час помилки читання або запису в базу даних SQLite."""
    pass
