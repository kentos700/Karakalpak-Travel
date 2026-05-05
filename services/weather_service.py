import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)


CITY_MAP = {
    "nukus": {"name": "Нукус", "lat": 42.4600, "lon": 59.6166},
    "muynak": {"name": "Муйнак", "lat": 43.7683, "lon": 59.0214},
    "khodjeyli": {"name": "Ходжейли", "lat": 42.4047, "lon": 59.4517},
    "turtkul": {"name": "Турткуль", "lat": 41.5500, "lon": 61.0167},
    "beruniy": {"name": "Беруний", "lat": 41.6911, "lon": 60.7525},
    "kungrad": {"name": "Кунград", "lat": 43.0225, "lon": 58.9236},
    "chimbay": {"name": "Чимбай", "lat": 42.9461, "lon": 59.7708},
}


class WeatherService:
    async def get_current_weather(self, city_key: str) -> str:
        city_info = CITY_MAP.get(city_key)
        if not city_info:
            return "Город не найден в списке погодных направлений."

        if not settings.weather_api_key:
            return (
                "Погодный API не настроен. Добавьте `WEATHER_API_KEY` в `.env`, "
                f"чтобы получать актуальную погоду по городу {city_info['name']}."
            )

        params = {
            "key": settings.weather_api_key,
            "q": f"{city_info['lat']},{city_info['lon']}",
            "lang": "ru",
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(settings.weather_api_url, params=params)
                data = response.json()

            if response.status_code in (401, 403):
                logger.warning("WeatherAPI unauthorized response for %s: %s", city_key, data)
                return (
                    "WeatherAPI отклонил запрос: `WEATHER_API_KEY` недействителен "
                    "или не имеет доступа к текущему ресурсу. Проверьте ключ в `.env` "
                    "и при необходимости создайте новый в кабинете WeatherAPI."
                )

            if response.status_code == 400:
                logger.warning("WeatherAPI bad request for %s: %s", city_key, data)
                error_message = data.get("error", {}).get("message", "Некорректный запрос к WeatherAPI.")
                return f"WeatherAPI вернул ошибку: {error_message}"

            response.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            logger.exception("Weather request failed: %s", exc)
            return "Не удалось получить данные о погоде. Попробуйте позже."

        current = data["current"]
        location = data["location"]
        weather = current["condition"]["text"]
        temp = current["temp_c"]
        feels_like = current["feelslike_c"]
        humidity = current["humidity"]
        wind = current["wind_kph"]
        updated_at = current["last_updated"]

        return (
            f"<b>Погода: {location['name']}</b>\n\n"
            f"Состояние: {weather}\n"
            f"Температура: {temp}°C\n"
            f"Ощущается как: {feels_like}°C\n"
            f"Влажность: {humidity}%\n"
            f"Ветер: {wind} км/ч\n"
            f"Обновлено: {updated_at}"
        )
