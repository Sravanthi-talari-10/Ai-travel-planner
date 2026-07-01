import os
import requests
import random

DESTINATION_COORDS = {
    "goa": (15.2993, 74.1240), "manali": (32.2432, 77.1892),
    "jaipur": (26.9124, 75.7873), "kerala": (10.8505, 76.2711),
    "paris": (48.8566, 2.3522), "bangkok": (13.7563, 100.5018),
    "bali": (-8.3405, 115.0920), "dubai": (25.2048, 55.2708),
}


def get_forecast(destination: str, days: int = 5):
    destination_key = destination.strip().lower()
    api_key = os.environ.get("OPENWEATHER_API_KEY")

    if api_key:
        coords = DESTINATION_COORDS.get(destination_key)
        if coords:
            lat, lon = coords
            try:
                url = "https://api.openweathermap.org/data/2.5/forecast"
                params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric", "cnt": days * 8}
                resp = requests.get(url, params=params, timeout=8)
                resp.raise_for_status()
                data = resp.json()
                return _summarize_openweather(data, days), False
            except Exception as e:
                print(f"[weather_service] API call failed, using mock: {e}")

    return _mock_forecast(destination_key, days), True


def _summarize_openweather(data, days):
    daily = {}
    for entry in data.get("list", []):
        date = entry["dt_txt"].split(" ")[0]
        daily.setdefault(date, []).append(entry)

    summary = []
    for date, entries in list(daily.items())[:days]:
        temps = [e["main"]["temp"] for e in entries]
        conditions = [e["weather"][0]["main"] for e in entries]
        main_condition = max(set(conditions), key=conditions.count)
        summary.append({
            "date": date,
            "avg_temp_c": round(sum(temps) / len(temps), 1),
            "condition": main_condition,
            "outdoor_friendly": main_condition not in ("Rain", "Thunderstorm", "Snow"),
        })
    return summary


def _mock_forecast(destination_key, days):
    """Deterministic-ish mock so demos look sensible without an API key."""
    climate_profiles = {
        "goa": ("Sunny", 31), "manali": ("Cloudy", 12), "jaipur": ("Clear", 34),
        "kerala": ("Rain", 27), "paris": ("Cloudy", 18), "bangkok": ("Sunny", 33),
        "bali": ("Sunny", 29), "dubai": ("Clear", 38),
    }
    base_condition, base_temp = climate_profiles.get(destination_key, ("Clear", 25))
    conditions_cycle = [base_condition, "Clear", "Cloudy", base_condition, "Rain"]

    forecast = []
    for i in range(days):
        condition = conditions_cycle[i % len(conditions_cycle)]
        temp = base_temp + random.uniform(-2, 2)
        forecast.append({
            "date": f"Day {i + 1}",
            "avg_temp_c": round(temp, 1),
            "condition": condition,
            "outdoor_friendly": condition not in ("Rain", "Thunderstorm", "Snow"),
        })
    return forecast
