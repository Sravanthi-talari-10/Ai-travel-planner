import os
import json
import joblib
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(HERE, "budget_model.pkl")
DEST_PATH = os.path.join(HERE, "..", "data", "destinations.json")

_model = None
_destinations = None


def _load():
    global _model, _destinations
    if _destinations is None:
        with open(DEST_PATH) as f:
            _destinations = json.load(f)
    if _model is None and os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
    return _model, _destinations


def predict_trip_cost(destination, duration, travelers, accommodation="mid-range",
                       transport="train", season="shoulder"):
    """
    Returns (predicted_cost, is_mock).
    Uses the trained RandomForest pipeline if available (ml/train_budget_model.py),
    otherwise falls back to a simple rule-of-thumb formula.
    """
    model, destinations = _load()
    destination_key = destination.strip().lower()
    dest_info = destinations.get(destination_key, {"base_daily_cost": 3000})
    base_daily_cost = dest_info["base_daily_cost"]

    if model is not None:
        try:
            row = pd.DataFrame([{
                "destination": destination_key,
                "accommodation": accommodation,
                "transport": transport,
                "season": season,
                "duration": duration,
                "travelers": travelers,
                "base_daily_cost": base_daily_cost,
            }])
            pred = float(model.predict(row)[0])
            return round(max(pred, 0), 2), False
        except Exception as e:
            print(f"[predict_budget] Model prediction failed, using fallback: {e}")

    # rule-based fallback (mirrors the synthetic data generator's formula, no ML)
    accommodation_multiplier = {"budget": 0.6, "mid-range": 1.0, "luxury": 2.2}.get(accommodation, 1.0)
    season_multiplier = {"off-peak": 0.85, "shoulder": 1.0, "peak": 1.35}.get(season, 1.0)
    transport_base = {"bus": 800, "train": 1500, "flight": 5000}.get(transport, 1500)

    lodging = base_daily_cost * accommodation_multiplier * duration
    food = base_daily_cost * 0.35 * duration * travelers
    transport_cost = transport_base * travelers
    activities = base_daily_cost * 0.25 * duration * travelers

    total = (lodging * (0.5 + 0.5 * travelers) + food + transport_cost + activities) * season_multiplier
    return round(total, 2), True
