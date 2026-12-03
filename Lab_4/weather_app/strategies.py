from abc import ABC, abstractmethod
from .models import WeatherReport

class RecommendationStrategy(ABC):
    """Шаблон Strategy: спільний інтерфейс для алгоритмів аналізу погоди."""
    @abstractmethod
    def recommend(self, weather: WeatherReport) -> str:
        pass

class WalkPlanningStrategy(RecommendationStrategy):
    """
    1. Стратегія планування прогулянки.
    Оцінює комфортність температури (від 10°C до 26°C) та ризик опадів (< 40%)
    на найближчі години, визначаючи найкраще вікно для прогулянки.
    """
    def recommend(self, weather: WeatherReport) -> str:
        sample = weather.intervals[:6] if weather.intervals else []
        if not sample:
            return "[Прогулянка] Недостатньо даних для планування прогулянки."

        good_slots = [
            i for i in sample
            if 10.0 <= i.temperature_c <= 26.0 and i.precipitation_probability < 40
        ]
        avg_temp = sum(i.temperature_c for i in sample) / len(sample)
        max_rain = max(i.precipitation_probability for i in sample)

        if len(good_slots) >= 3:
            best_time = good_slots[0].forecast_time[-5:]
            return (f"[Прогулянка] Чудовий час для прогулянки! Найкращий старт о {best_time} "
                    f"(сер. темп. {avg_temp:.1f}°C, макс. імовірність опадів {max_rain}%).")
        elif good_slots:
            best_time = good_slots[0].forecast_time[-5:]
            return (f"[Прогулянка] Можна вийти на коротку прогулянку близько {best_time}, "
                    f"але погода мінлива (сер. темп. {avg_temp:.1f}°C, опади до {max_rain}%).")
        else:
            return (f"[Прогулянка] Прогулянку краще відкласти: несприятливі умови "
                    f"(сер. темп. {avg_temp:.1f}°C, імовірність опадів до {max_rain}%).")

class ClothingSelectionStrategy(RecommendationStrategy):
    """
    2. Стратегія вибору одягу.
    Аналізує мінімальну температуру та перепад температур у найближчі часові інтервали.
    """
    def recommend(self, weather: WeatherReport) -> str:
        sample = weather.intervals[:6] if weather.intervals else []
        if not sample:
            return "[Одяг] Недостатньо даних для підбору одягу."

        min_temp = min(i.temperature_c for i in sample)
        max_temp = max(i.temperature_c for i in sample)
        max_rain = max(i.precipitation_probability for i in sample)

        if min_temp < 0:
            base = "зимова куртка, термобілизна, шапка та рукавиці"
        elif min_temp < 10:
            base = "тепла куртка або пальто, худі чи светр"
        elif min_temp < 18:
            base = "легка вітрівка або джинсова куртка, лонгслів"
        else:
            base = "футболка та легкий літній одяг"

        extras = []
        if (max_temp - min_temp) >= 6.0:
            extras.append("одягайтеся багатошарово через перепад температур")
        if max_rain >= 50:
            extras.append("оберіть водонепроникне взуття")

        extra_str = f" ({', '.join(extras)})" if extras else ""
        return f"[Одяг] Рекомендовано: {base}{extra_str}. Мін. темп.: {min_temp:.1f}°C."

class RainPreparationStrategy(RecommendationStrategy):
    """
    3. Стратегія підготовки до опадів.
    Аналізує пікову та середню імовірність опадів для визначення потреби у парасольці чи дощовику.
    """
    def recommend(self, weather: WeatherReport) -> str:
        sample = weather.intervals[:6] if weather.intervals else []
        if not sample:
            return "[Опади] Недостатньо даних для аналізу опадів."

        max_prob = max(i.precipitation_probability for i in sample)
        avg_prob = sum(i.precipitation_probability for i in sample) / len(sample)
        rainy_hours = [i.forecast_time[-5:] for i in sample if i.precipitation_probability >= 50]

        if max_prob >= 70:
            hours_str = ", ".join(rainy_hours[:3])
            return (f"[Опади] Обов'язково візьміть міцну парасольку або дощовик! "
                    f"Високий ризик дощу ({max_prob}%) у години: {hours_str}.")
        elif max_prob >= 35 or avg_prob >= 25:
            return (f"[Опади] Покладіть у рюкзак компактну парасольку про всяк випадок "
                    f"(пікова імовірність опадів {max_prob}%, середня {avg_prob:.0f}%).")
        else:
            return f"[Опади] Опадів не очікується (макс. імовірність лише {max_prob}%). Парасолька не потрібна."
