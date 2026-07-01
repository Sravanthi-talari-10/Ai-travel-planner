from flask import Blueprint, request, jsonify
from services.weather_service import get_forecast

weather_bp = Blueprint("weather", __name__)


@weather_bp.route("/forecast", methods=["GET"])
def forecast():
    destination = request.args.get("destination")
    days = int(request.args.get("days", 5))
    if not destination:
        return jsonify({"error": "Missing query param: destination"}), 400

    data, is_mock = get_forecast(destination, days)
    return jsonify({"forecast": data, "used_mock": is_mock})
