"""
Trains a RandomForestRegressor to predict total trip cost.

In a real project you'd replace the synthetic data generator below with
actual historical trip/booking data (scraped, from a partner API, or a
public Kaggle travel-cost dataset). The pipeline (features -> model ->
pickle) stays the same either way, which is the point of this script:
swap generate_synthetic_dataset() for a real data loader later.

Run: python ml/train_budget_model.py
"""
import json
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "..", "data", "destinations.json")
MODEL_PATH = os.path.join(HERE, "budget_model.pkl")

ACCOMMODATION_TYPES = ["budget", "mid-range", "luxury"]
TRANSPORT_TYPES = ["bus", "train", "flight"]
SEASONS = ["off-peak", "shoulder", "peak"]

ACCOMMODATION_MULTIPLIER = {"budget": 0.6, "mid-range": 1.0, "luxury": 2.2}
TRANSPORT_BASE_COST = {"bus": 800, "train": 1500, "flight": 5000}
SEASON_MULTIPLIER = {"off-peak": 0.85, "shoulder": 1.0, "peak": 1.35}


def generate_synthetic_dataset(n_samples=4000, seed=42):
    rng = np.random.default_rng(seed)

    with open(DATA_PATH) as f:
        destinations = json.load(f)
    dest_names = list(destinations.keys())

    rows = []
    for _ in range(n_samples):
        dest = rng.choice(dest_names)
        base_daily = destinations[dest]["base_daily_cost"]
        duration = int(rng.integers(2, 15))
        travelers = int(rng.integers(1, 6))
        accommodation = rng.choice(ACCOMMODATION_TYPES)
        transport = rng.choice(TRANSPORT_TYPES)
        season = rng.choice(SEASONS)

        # ground-truth cost formula with noise -- this is what the model learns
        lodging_cost = base_daily * ACCOMMODATION_MULTIPLIER[accommodation] * duration
        food_cost = base_daily * 0.35 * duration * travelers
        transport_cost = TRANSPORT_BASE_COST[transport] * travelers * (1 + duration * 0.03)
        activities_cost = base_daily * 0.25 * duration * travelers

        subtotal = (lodging_cost * (0.5 + 0.5 * travelers) + food_cost + transport_cost + activities_cost)
        total = subtotal * SEASON_MULTIPLIER[season]
        noise = rng.normal(1.0, 0.08)
        total = max(total * noise, 1000)

        rows.append({
            "destination": dest,
            "duration": duration,
            "travelers": travelers,
            "accommodation": accommodation,
            "transport": transport,
            "season": season,
            "base_daily_cost": base_daily,
            "total_cost": round(total, 2),
        })

    return pd.DataFrame(rows)


def build_pipeline():
    categorical = ["destination", "accommodation", "transport", "season"]
    numeric = ["duration", "travelers", "base_daily_cost"]

    preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ], remainder="passthrough")

    model = RandomForestRegressor(n_estimators=200, max_depth=12, random_state=42)

    pipeline = Pipeline([
        ("preprocess", preprocessor),
        ("model", model),
    ])
    return pipeline, categorical + numeric


def main():
    df = generate_synthetic_dataset()
    feature_cols = ["destination", "accommodation", "transport", "season",
                     "duration", "travelers", "base_daily_cost"]
    X = df[feature_cols]
    y = df["total_cost"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline, _ = build_pipeline()
    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    print(f"Validation MAE: {mae:.2f}")
    print(f"Validation R^2: {r2:.4f}")

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")


if __name__ == "__main__":
    main()
