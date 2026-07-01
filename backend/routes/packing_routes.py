from flask import Blueprint, request, jsonify
from services.weather_service import get_forecast
from services.packing_service import generate_packing_list

packing_bp = Blueprint("packing", __name__)


@packing_bp.route("/generate", methods=["POST"])
def generate():
    data = request.get_json(force=True)
    destination = data.get("destination")
    duration = data.get("duration")
    interests = data.get("interests", [])

    if not destination or not duration:
        return jsonify({"error": "Missing fields: destination, duration"}), 400

    forecast, _ = get_forecast(destination, min(int(duration), 5))
    packing_list = generate_packing_list(destination, int(duration), interests, forecast)

    return jsonify({"packing_list": packing_list, "based_on_forecast": forecast})
