from flask import Blueprint, request, jsonify
from extensions import db
from models import Expense, Trip

expense_bp = Blueprint("expense", __name__)


@expense_bp.route("/", methods=["POST"])
def add_expense():
    data = request.get_json(force=True)
    required = ["trip_id", "category", "amount"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    expense = Expense(
        trip_id=data["trip_id"],
        category=data["category"],
        label=data.get("label", ""),
        amount=float(data["amount"]),
        day=data.get("day", 1),
    )
    db.session.add(expense)
    db.session.commit()

    return jsonify({"expense": expense.to_dict(), **_budget_status(data["trip_id"])})


@expense_bp.route("/trip/<int:trip_id>", methods=["GET"])
def list_expenses(trip_id):
    expenses = Expense.query.filter_by(trip_id=trip_id).order_by(Expense.day).all()
    return jsonify({
        "expenses": [e.to_dict() for e in expenses],
        **_budget_status(trip_id),
    })


@expense_bp.route("/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    trip_id = expense.trip_id
    db.session.delete(expense)
    db.session.commit()
    return jsonify({"deleted": True, **_budget_status(trip_id)})


def _budget_status(trip_id):
    trip = Trip.query.get(trip_id)
    if not trip:
        return {}
    total_spent = sum(e.amount for e in trip.expenses)
    return {
        "total_spent": round(total_spent, 2),
        "budget": trip.budget,
        "over_budget": total_spent > trip.budget,
        "remaining": round(trip.budget - total_spent, 2),
    }
