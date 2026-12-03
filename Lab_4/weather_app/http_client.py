import json
import urllib.parse
import urllib.request
import urllib.error
from .exceptions import ExternalServiceError, InvalidWeatherDataError

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

def http_get_json(url: str, params: dict, timeout: int = 10) -> dict:
    """Виконує HTTP GET запит через requests (або urllib як резерв) та повертає JSON."""
    if HAS_REQUESTS:
        try:
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout as e:
            raise ExternalServiceError(f"Перевищено час очікування відповіді від {url}") from e
        except requests.exceptions.HTTPError as e:
            raise ExternalServiceError(f"HTTP-помилка від сервісу {url}: {e}") from e
        except requests.exceptions.RequestException as e:
            raise ExternalServiceError(f"Помилка мережі при зверненні до {url}: {e}") from e
        except ValueError as e:
            raise InvalidWeatherDataError("Отримано некоректний JSON від сервісу") from e
    else:
        query_string = urllib.parse.urlencode(params)
        full_url = f"{url}?{query_string}"
        try:
            req = urllib.request.Request(full_url, headers={"User-Agent": "WeatherAssistant/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status >= 400:
                    raise ExternalServiceError(f"HTTP-помилка {resp.status} від сервісу {url}")
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            raise ExternalServiceError(f"HTTP-помилка {e.code} від сервісу {url}") from e
        except urllib.error.URLError as e:
            raise ExternalServiceError(f"Помилка з'єднання або таймаут ({url}): {e.reason}") from e
        except TimeoutError as e:
            raise ExternalServiceError(f"Перевищено час очікування відповіді від {url}") from e
        except json.JSONDecodeError as e:
            raise InvalidWeatherDataError("Отримано некоректний JSON від сервісу") from e
