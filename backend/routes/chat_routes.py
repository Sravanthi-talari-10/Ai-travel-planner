from flask import Blueprint, request, jsonify
from models import Trip
from services.chat_service import get_chat_reply

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    message = data.get("message")
    trip_id = data.get("trip_id")

    if not message:
        return jsonify({"error": "Missing field: message"}), 400

    trip_context = {}
    if trip_id:
        trip = Trip.query.get(trip_id)
        if trip:
            trip_context = trip.to_dict()

    reply, is_mock = get_chat_reply(message, trip_context)
    return jsonify({"reply": reply, "used_mock": is_mock})
