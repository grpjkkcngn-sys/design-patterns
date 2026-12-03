import sqlite3
from typing import List, Dict, Any
from .models import WeatherReport
from .exceptions import HistoryStorageError

class WeatherHistory:
    """Компонент збереження історії прогнозів у реляційній БД SQLite."""
    def __init__(self, db_path: str = "weather_history.db", max_intervals_to_save: int = 3):
        self.db_path = db_path
        self.max_intervals_to_save = max_intervals_to_save
        self._init_db()

    def _init_db(self) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS forecast_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        city TEXT NOT NULL,
                        latitude REAL NOT NULL,
                        longitude REAL NOT NULL,
                        retrieved_at TEXT NOT NULL,
                        forecast_time TEXT NOT NULL,
                        temperature_c REAL NOT NULL,
                        precipitation_probability INTEGER NOT NULL,
                        source TEXT NOT NULL
                    )
                """)
                conn.commit()
        except sqlite3.Error as e:
            raise HistoryStorageError(f"Помилка ініціалізації БД SQLite: {e}") from e

    def save(self, report: WeatherReport) -> int:
        """Зберігає перші N найближчих часових інтервалів прогнозу з параметризованим SQL-запитом."""
        intervals = report.intervals[:self.max_intervals_to_save]
        if not intervals:
            return 0
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                rows = [
                    (
                        report.location.name,
                        report.location.latitude,
                        report.location.longitude,
                        report.retrieved_at,
                        item.forecast_time,
                        item.temperature_c,
                        item.precipitation_probability,
                        report.source
                    )
                    for item in intervals
                ]
                cursor.executemany("""
                    INSERT INTO forecast_history (
                        city, latitude, longitude, retrieved_at,
                        forecast_time, temperature_c, precipitation_probability, source
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, rows)
                conn.commit()
                return len(rows)
        except sqlite3.Error as e:
            raise HistoryStorageError(f"Помилка запису прогнозу до SQLite: {e}") from e

    def get_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Повертає останні збережені записи історії."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, city, latitude, longitude, retrieved_at,
                           forecast_time, temperature_c, precipitation_probability, source
                    FROM forecast_history
                    ORDER BY id DESC
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise HistoryStorageError(f"Помилка читання останніх записів з SQLite: {e}") from e

    def get_by_city(self, city_name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Повертає історію прогнозів для заданого населеного пункту (без урахування регістру)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, city, latitude, longitude, retrieved_at,
                           forecast_time, temperature_c, precipitation_probability, source
                    FROM forecast_history
                    WHERE LOWER(city) = LOWER(?)
                    ORDER BY id DESC
                    LIMIT ?
                """, (city_name.strip(), limit))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise HistoryStorageError(f"Помилка пошуку історії міста у SQLite: {e}") from e
