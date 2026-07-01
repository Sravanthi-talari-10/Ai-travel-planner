from flask import Blueprint, request, jsonify
from ml.predict_budget import predict_trip_cost

budget_bp = Blueprint("budget", __name__)


@budget_bp.route("/predict", methods=["POST"])
def predict_budget():
    data = request.get_json(force=True)
    required = ["destination", "duration", "travelers"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    predicted_cost, is_mock = predict_trip_cost(
        destination=data["destination"],
        duration=int(data["duration"]),
        travelers=int(data["travelers"]),
        accommodation=data.get("accommodation_type", "mid-range"),
        transport=data.get("transport_type", "train"),
        season=data.get("season", "shoulder"),
    )

    result = {"predicted_cost": predicted_cost, "used_fallback_formula": is_mock}

    user_budget = data.get("budget")
    if user_budget:
        result["over_budget"] = predicted_cost > float(user_budget)
        result["difference"] = round(predicted_cost - float(user_budget), 2)

    return jsonify(result)
