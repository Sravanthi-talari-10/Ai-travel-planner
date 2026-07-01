from datetime import datetime
from extensions import db


class Trip(db.Model):
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(120), nullable=False)
    destination = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.String(20), nullable=False)
    end_date = db.Column(db.String(20), nullable=False)
    travelers = db.Column(db.Integer, default=1)
    budget = db.Column(db.Float, default=0.0)
    interests = db.Column(db.String(300), default="")
    itinerary_json = db.Column(db.Text)  # serialized day-by-day plan
    predicted_cost = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    expenses = db.relationship(
        "Expense", backref="trip", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self, include_itinerary=True):
        data = {
            "id": self.id,
            "source": self.source,
            "destination": self.destination,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "travelers": self.travelers,
            "budget": self.budget,
            "interests": self.interests.split(",") if self.interests else [],
            "predicted_cost": self.predicted_cost,
            "created_at": self.created_at.isoformat(),
        }
        if include_itinerary:
            import json

            data["itinerary"] = (
                json.loads(self.itinerary_json) if self.itinerary_json else None
            )
        return data


class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=False)
    category = db.Column(db.String(60), nullable=False)  # food, hotel, transport...
    label = db.Column(db.String(200), default="")
    amount = db.Column(db.Float, nullable=False)
    day = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "trip_id": self.trip_id,
            "category": self.category,
            "label": self.label,
            "amount": self.amount,
            "day": self.day,
            "created_at": self.created_at.isoformat(),
        }
