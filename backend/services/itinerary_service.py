import json
import random
from datetime import datetime, timedelta

from services.llm_service import call_llm, has_llm
from services.route_optimizer import optimize_stops
from services.weather_service import DESTINATION_COORDS

ACTIVITY_BANK = {
    "nature": ["Nature trail walk", "Botanical garden visit", "Sunrise viewpoint hike", "Lakeside picnic"],
    "food": ["Local street food crawl", "Cooking class", "Signature restaurant dinner", "Cafe hopping"],
    "adventure": ["Water sports session", "Zip-lining", "Scuba diving trial", "ATV desert ride"],
    "shopping": ["Local market shopping", "Handicraft bazaar visit", "Mall & boutique browsing"],
    "temples": ["Historic temple tour", "Heritage walk", "Old town exploration"],
    "beaches": ["Beach relaxation", "Sunset beach walk", "Beach shack lunch"],
    "nightlife": ["Rooftop bar evening", "Night market visit", "Live music venue"],
    "art": ["Art museum visit", "Local gallery tour", "Street art walking tour"],
}


def _mock_attraction_coords(destination_key, i):
    base = DESTINATION_COORDS.get(destination_key, (20.0, 78.0))
    # small deterministic-ish offsets so stops spread out but stay near the destination
    offset = ((i * 0.013) % 0.05 - 0.025, (i * 0.021) % 0.05 - 0.025)
    return round(base[0] + offset[0], 5), round(base[1] + offset[1], 5)


def generate_itinerary(destination, start_date, end_date, budget, travelers, interests):
    duration = (datetime.fromisoformat(end_date) - datetime.fromisoformat(start_date)).days + 1
    duration = max(duration, 1)
    destination_key = destination.strip().lower()

    if has_llm():
        text, is_mock = _generate_with_llm(destination, duration, budget, travelers, interests)
        if not is_mock:
            try:
                data = json.loads(text)
                return _post_process(data["days"], destination_key), False
            except Exception as e:
                print(f"[itinerary_service] Failed to parse LLM output, using mock: {e}")

    return _generate_mock(destination_key, duration, start_date, interests, travelers), True


def _generate_with_llm(destination, duration, budget, travelers, interests):
    system_prompt = (
        "You are a travel planning assistant. Respond ONLY with valid JSON, no prose, "
        "matching this schema: {\"days\": [{\"day\": 1, \"theme\": str, "
        "\"attractions\": [{\"name\": str, \"time\": str, \"notes\": str}], "
        "\"estimated_cost\": number}]}"
    )
    user_prompt = (
        f"Plan a {duration}-day trip to {destination} for {travelers} traveler(s) "
        f"with a total budget of {budget}. Interests: {', '.join(interests) if interests else 'general sightseeing'}. "
        f"Include 3-4 attractions/activities per day matching those interests, roughly in a "
        f"sensible visiting order, with a realistic estimated cost per day in the same currency as the budget."
    )
    return call_llm(system_prompt, user_prompt, json_mode=True)


def _post_process(days, destination_key):
    """Attach mock coordinates to LLM-generated attractions and route-optimize each day."""
    for day in days:
        stops = []
        for i, a in enumerate(day.get("attractions", [])):
            lat, lon = _mock_attraction_coords(destination_key, i + day.get("day", 1) * 10)
            stops.append({**a, "lat": lat, "lon": lon})
        optimized, total_km = optimize_stops(stops)
        day["attractions"] = optimized
        day["estimated_travel_km"] = total_km
    return days


def _generate_mock(destination_key, duration, start_date, interests, travelers):
    interests = interests or ["nature", "food"]
    start = datetime.fromisoformat(start_date)
    days = []

    for d in range(duration):
        date = (start + timedelta(days=d)).isoformat()
        day_interests = [interests[d % len(interests)], interests[(d + 1) % len(interests)]]
        pool = []
        for interest in day_interests:
            pool.extend(ACTIVITY_BANK.get(interest, ["Free exploration time"]))
        random.shuffle(pool)
        chosen = pool[:3] if len(pool) >= 3 else pool + ["Local exploration"] * (3 - len(pool))

        stops = []
        times = ["09:00 AM", "01:00 PM", "05:00 PM"]
        for i, activity in enumerate(chosen):
            lat, lon = _mock_attraction_coords(destination_key, i + d * 10)
            stops.append({
                "name": activity,
                "time": times[i % len(times)],
                "notes": f"Recommended for travelers interested in {day_interests[i % len(day_interests)]}",
                "lat": lat, "lon": lon,
            })

        optimized, total_km = optimize_stops(stops)
        est_cost = round(1500 * travelers + 400 * len(optimized), 2)

        days.append({
            "day": d + 1,
            "date": date,
            "theme": " & ".join(day_interests).title(),
            "attractions": optimized,
            "estimated_cost": est_cost,
            "estimated_travel_km": total_km,
        })

    return days
