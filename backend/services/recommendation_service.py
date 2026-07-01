import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")

with open(os.path.join(DATA_DIR, "hotels.json")) as f:
    HOTELS = json.load(f)

with open(os.path.join(DATA_DIR, "restaurants.json")) as f:
    RESTAURANTS = json.load(f)


def recommend_hotels(destination, budget_per_night=None, family_friendly=None,
                      preferred_type=None, top_n=5):
    destination_key = destination.strip().lower()
    candidates = [h for h in HOTELS if h["destination"] == destination_key]

    scored = []
    for h in candidates:
        score = h["rating"] * 2                       # rating weighs heavily
        score -= h["distance_km"] * 0.5                # closer is better
        if budget_per_night:
            if h["price_per_night"] <= budget_per_night:
                score += 2
            else:
                overage_ratio = (h["price_per_night"] - budget_per_night) / budget_per_night
                score -= overage_ratio * 5              # penalize going over budget
        if family_friendly is not None and h["family_friendly"] == family_friendly:
            score += 1.5
        if preferred_type and h["type"] == preferred_type:
            score += 1.5
        scored.append((score, h))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [h for _, h in scored[:top_n]]


def recommend_restaurants(destination, cuisine_preferences=None, max_price_level=None,
                           veg_only=False, vegan_only=False, romantic_only=False, top_n=5):
    destination_key = destination.strip().lower()
    candidates = [r for r in RESTAURANTS if r["destination"] == destination_key]

    if veg_only:
        candidates = [r for r in candidates if r["veg_friendly"]]
    if vegan_only:
        candidates = [r for r in candidates if r["vegan_options"]]
    if romantic_only:
        candidates = [r for r in candidates if r["romantic"]]
    if max_price_level:
        candidates = [r for r in candidates if r["price_level"] <= max_price_level]

    scored = []
    for r in candidates:
        score = r["rating"] * 2
        if cuisine_preferences:
            overlap = set(c.lower() for c in cuisine_preferences) & set(c.lower() for c in r["cuisine"])
            score += len(overlap) * 2
        scored.append((score, r))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [r for _, r in scored[:top_n]]
