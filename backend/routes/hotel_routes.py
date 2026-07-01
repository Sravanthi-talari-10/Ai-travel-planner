from flask import Blueprint, request, jsonify
from services.recommendation_service import recommend_hotels

hotel_bp = Blueprint("hotel", __name__)


@hotel_bp.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json(force=True)
    if "destination" not in data:
        return jsonify({"error": "Missing field: destination"}), 400

    results = recommend_hotels(
        destination=data["destination"],
        budget_per_night=data.get("budget_per_night"),
        family_friendly=data.get("family_friendly"),
        preferred_type=data.get("preferred_type"),
        top_n=data.get("top_n", 5),
    )
    return jsonify({"hotels": results})
