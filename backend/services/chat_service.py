import json
import re
from services.llm_service import call_llm, has_llm


def get_chat_reply(message, trip_context=None):
    trip_context = trip_context or {}

    if has_llm():
        system_prompt = (
            "You are a friendly, concise travel assistant embedded in a trip-planning app. "
            "You know the user's current trip details and itinerary (given as JSON context). "
            "Answer their question directly, referencing specific days/attractions/budget when relevant. "
            "Keep replies under 120 words."
        )
        user_prompt = (
            f"Trip context: {json.dumps(trip_context)[:4000]}\n\nUser question: {message}"
        )
        text, is_mock = call_llm(system_prompt, user_prompt)
        if not is_mock:
            return text, False

    return _rule_based_reply(message, trip_context), True


def _rule_based_reply(message, trip_context):
    """Simple intent matching so the chat still feels responsive with no LLM key configured."""
    msg = message.lower()
    itinerary = trip_context.get("itinerary") or []

    day_match = re.search(r"day\s*(\d+)", msg)
    if day_match:
        day_num = int(day_match.group(1))
        day_plan = next((d for d in itinerary if d.get("day") == day_num), None)
        if day_plan:
            names = ", ".join(a["name"] for a in day_plan.get("attractions", []))
            return (f"On Day {day_num} ({day_plan.get('theme', 'exploring')}) you have: {names}. "
                    f"Estimated cost for the day: {day_plan.get('estimated_cost', 'N/A')}.")
        return f"I don't have a plan for Day {day_num} yet -- generate a full itinerary first."

    if "romantic" in msg or "dinner" in msg:
        return ("For a romantic dinner, look for restaurants tagged 'romantic' in the "
                "Restaurants tab -- I've filtered a few rooftop and waterfront spots for you there.")

    if "budget" in msg and "hotel" in msg:
        return ("Check the Hotels tab and set the type filter to 'budget' -- I'll rank "
                "them by rating and distance to the coast/city center.")

    if "budget" in msg:
        predicted = trip_context.get("predicted_cost")
        budget = trip_context.get("budget")
        if predicted and budget:
            if predicted > budget:
                return (f"Your predicted cost is {predicted:,.0f} against a budget of {budget:,.0f} -- "
                         f"about {predicted - budget:,.0f} over. Try switching to budget accommodation "
                         f"or a cheaper transport mode to close the gap.")
            return f"You're on track -- predicted cost {predicted:,.0f} is within your {budget:,.0f} budget."
        return "Generate a budget prediction first (Budget tab) and I can tell you if you're on track."

    if "pack" in msg or "weather" in msg:
        return "Check the Packing List tab -- it's generated from the live weather forecast for your dates."

    return ("I can help with itinerary questions (\"what's on day 2?\"), restaurant picks, "
            "hotel suggestions, or budget checks. Try asking one of those!")
