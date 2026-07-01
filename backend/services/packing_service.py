BASE_ITEMS = ["Phone charger", "ID / passport", "Reusable water bottle", "Toiletries kit", "Face masks & sanitizer"]

ACTIVITY_ITEMS = {
    "beaches": ["Swimwear", "Flip-flops", "Beach towel", "Sunscreen (SPF 50+)"],
    "adventure": ["Sports shoes", "Quick-dry clothes", "Small first-aid kit"],
    "nature": ["Comfortable hiking shoes", "Insect repellent", "Light backpack"],
    "temples": ["Modest clothing (shoulders/knees covered)", "Socks (for barefoot temple entry)"],
    "shopping": ["Foldable extra bag", "Comfortable walking shoes"],
    "nightlife": ["Smart-casual outfit", "Portable phone charger"],
    "food": ["Antacid / digestive tablets"],
    "art": ["Small notebook", "Comfortable walking shoes"],
}

WEATHER_ITEMS = {
    "Rain": ["Compact umbrella", "Waterproof jacket", "Waterproof phone pouch"],
    "Clear": ["Sunglasses", "Sunscreen", "Cap/hat"],
    "Sunny": ["Sunglasses", "Sunscreen", "Cap/hat", "Light cotton clothing"],
    "Cloudy": ["Light jacket"],
    "Snow": ["Thermal wear", "Gloves", "Woolen cap", "Heavy jacket"],
    "Thunderstorm": ["Waterproof jacket", "Compact umbrella"],
}


def generate_packing_list(destination, duration, interests, forecast):
    items = set(BASE_ITEMS)

    for interest in interests or []:
        items.update(ACTIVITY_ITEMS.get(interest, []))

    conditions_seen = {day["condition"] for day in forecast} if forecast else set()
    for condition in conditions_seen:
        items.update(WEATHER_ITEMS.get(condition, []))

    avg_temp = None
    if forecast:
        temps = [d["avg_temp_c"] for d in forecast if "avg_temp_c" in d]
        if temps:
            avg_temp = sum(temps) / len(temps)
    if avg_temp is not None:
        if avg_temp < 15:
            items.update(["Heavy jacket", "Thermal wear"])
        elif avg_temp > 30:
            items.update(["Extra t-shirts", "Electrolyte sachets"])

    # duration-based clothing quantity guidance (rough rule of thumb)
    outfit_count = min(duration, 7)
    items.add(f"~{outfit_count} sets of clothing (laundry after day 7 for longer trips)")

    return sorted(items)
