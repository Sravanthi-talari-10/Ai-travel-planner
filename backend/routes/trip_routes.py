import json
from flask import Blueprint, request, jsonify

from extensions import db
from models import Trip
from services.itinerary_service import generate_itinerary
from services.recommendation_service import recommend_hotels
from ml.predict_budget import predict_trip_cost

trip_bp = Blueprint("trip", __name__)


@trip_bp.route("/plan", methods=["POST"])
def plan_trip():
    data = request.get_json(force=True)

    required = ["source", "destination", "start_date", "end_date", "budget", "travelers"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    interests = data.get("interests", [])

    itinerary, is_mock = generate_itinerary(
        destination=data["destination"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        budget=data["budget"],
        travelers=data["travelers"],
        interests=interests,
    )

    duration = len(itinerary)
    accommodation = data.get("accommodation_type", "mid-range")
    transport = data.get("transport_type", "train")
    season = data.get("season", "shoulder")

    predicted_cost, budget_is_mock = predict_trip_cost(
        destination=data["destination"], duration=duration, travelers=data["travelers"],
        accommodation=accommodation, transport=transport, season=season,
    )

    trip = Trip(
        source=data["source"],
        destination=data["destination"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        travelers=data["travelers"],
        budget=data["budget"],
        interests=",".join(interests),
        itinerary_json=json.dumps(itinerary),
        predicted_cost=predicted_cost,
    )
    db.session.add(trip)
    db.session.commit()

    over_budget = predicted_cost > float(data["budget"])
    suggestions = []
    if over_budget:
        cheaper_hotels = recommend_hotels(data["destination"], preferred_type="budget", top_n=3)
        suggestions.append(
            f"Predicted cost exceeds your budget by {predicted_cost - float(data['budget']):.0f}. "
            f"Consider budget-type accommodation or a cheaper transport mode."
        )
        if cheaper_hotels:
            suggestions.append(
                "Cheaper stays worth considering: " +
                ", ".join(h["name"] for h in cheaper_hotels)
            )

    return jsonify({
        "trip_id": trip.id,
        "itinerary": itinerary,
        "predicted_cost": predicted_cost,
        "over_budget": over_budget,
        "suggestions": suggestions,
        "used_mock_itinerary": is_mock,
        "used_mock_budget_model": budget_is_mock,
    })


@trip_bp.route("/<int:trip_id>", methods=["GET"])
def get_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    return jsonify(trip.to_dict())


@trip_bp.route("/", methods=["GET"])
def list_trips():
    trips = Trip.query.order_by(Trip.created_at.desc()).all()
    return jsonify([t.to_dict(include_itinerary=False) for t in trips])
