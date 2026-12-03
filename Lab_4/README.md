# Weather Assistant (Лабораторна робота № 4)

Програмний застосунок для отримання, аналізу та збереження прогнозів погоди з використанням Open-Meteo API, SQLite та шаблонів проєктування **Adapter**, **Facade**, **Decorator** і **Strategy**.

## Структура проєкту
- `weather_app/models.py` — внутрішня модель даних (`CityLocation`, `HourlyForecast`, `WeatherReport`).
- `weather_app/adapter.py` — **Adapter** (`WeatherAdapter`), який валідує та перетворює сирий JSON від Open-Meteo (`temperature_2m`, `precipitation_probability`, `time`) у внутрішню модель `WeatherReport`.
- `weather_app/provider.py` — інтерфейс `IForecastProvider` та реалізація `ForecastProvider` для HTTP-запитів.
- `weather_app/decorator.py` — **Decorator** (`ForecastCacheDecorator`), який додає TTL-кешування в оперативній пам'яті (за замовчуванням 10 хвилин / 600 с) без модифікації `ForecastProvider`.
- `weather_app/strategies.py` — **Strategy** (`RecommendationStrategy`) та 3 конкретні алгоритми:
  1. `WalkPlanningStrategy` (оцінка вікна для прогулянки: темп. 10..26°C та опади < 40%).
  2. `ClothingSelectionStrategy` (підбір одягу за мінімальною температурою та перепадом температур >= 6°C).
  3. `RainPreparationStrategy` (аналіз пікової >= 70% та середньої >= 25% імовірності опадів).
- `weather_app/history.py` — `WeatherHistory` для збереження історії у `weather_history.db` (SQLite) із параметризованими SQL-запитами (`?`).
- `weather_app/facade.py` — **Facade** (`WeatherFacade`), який надає єдиний метод `get_weather(city)` та координує всі підсистеми.
- `main.py` — послідовне виконання всіх 5 експериментів із розділу 7 методички.
- `tests/test_weather_assistant.py` — модульні тести (`unittest`).

## Запуск
```bash
python3 -m unittest discover -s tests
python3 main.py
```
