from flask import Blueprint, request, jsonify
from services.recommendation_service import recommend_restaurants

restaurant_bp = Blueprint("restaurant", __name__)


@restaurant_bp.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json(force=True)
    if "destination" not in data:
        return jsonify({"error": "Missing field: destination"}), 400

    results = recommend_restaurants(
        destination=data["destination"],
        cuisine_preferences=data.get("cuisine_preferences"),
        max_price_level=data.get("max_price_level"),
        veg_only=data.get("veg_only", False),
        vegan_only=data.get("vegan_only", False),
        romantic_only=data.get("romantic_only", False),
        top_n=data.get("top_n", 5),
    )
    return jsonify({"restaurants": results})
