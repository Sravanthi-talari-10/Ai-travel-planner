from routes.trip_routes import trip_bp
from routes.budget_routes import budget_bp
from routes.hotel_routes import hotel_bp
from routes.restaurant_routes import restaurant_bp
from routes.weather_routes import weather_bp
from routes.chat_routes import chat_bp
from routes.packing_routes import packing_bp
from routes.expense_routes import expense_bp


def register_routes(app):
    app.register_blueprint(trip_bp, url_prefix="/api/trip")
    app.register_blueprint(budget_bp, url_prefix="/api/budget")
    app.register_blueprint(hotel_bp, url_prefix="/api/hotels")
    app.register_blueprint(restaurant_bp, url_prefix="/api/restaurants")
    app.register_blueprint(weather_bp, url_prefix="/api/weather")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(packing_bp, url_prefix="/api/packing")
    app.register_blueprint(expense_bp, url_prefix="/api/expenses")
