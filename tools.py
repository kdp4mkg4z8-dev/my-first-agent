import json
import urllib.parse
import urllib.request
from datetime import date, timedelta


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def get_weather(destination: str, days: int, start_date: str = "") -> list[str]:
    """查目的地从出发日期起 days 天的天气。查不到返回空列表。"""
    try:
        start = date.fromisoformat(start_date) if start_date else date.today()
    except ValueError:
        print("出发日期格式不对，应为 YYYY-MM-DD")
        return []

    if (start - date.today()).days > 16:
        print("出发日期太远，天气预报查不到")
        return []

    try:
        query = urllib.parse.quote(destination)
        geo = _get_json(
            f"https://geocoding-api.open-meteo.com/v1/search?name={query}&count=1&language=zh"
        )
        if not geo.get("results"):
            return []
        place = geo["results"][0]
        lat, lon = place["latitude"], place["longitude"]
        end = start + timedelta(days=days - 1)

        forecast = _get_json(
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
            f"&start_date={start.isoformat()}&end_date={end.isoformat()}&timezone=auto"
        )
        daily = forecast["daily"]
        lines = []
        for i in range(len(daily["time"])):
            lines.append(
                f"{daily['time'][i]}：{daily['temperature_2m_min'][i]}~{daily['temperature_2m_max'][i]}°C，"
                f"降雨概率 {daily['precipitation_probability_max'][i]}%"
            )
        return lines
    except Exception as e:
        print(f"天气查询失败，先跳过：{e}")
        return []
