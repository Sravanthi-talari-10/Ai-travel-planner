"""
Optimizes the visiting order of a list of stops using a nearest-neighbor
construction followed by 2-opt local search -- a standard, explainable
approach for small daily stop-counts (typically 3-8 attractions/day),
where an exact TSP solver would be overkill.
"""
import math


def haversine_km(a, b):
    lat1, lon1 = a
    lat2, lon2 = b
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    h = (math.sin(d_phi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(h))


def _total_distance(order, coords):
    return sum(
        haversine_km(coords[order[i]], coords[order[i + 1]])
        for i in range(len(order) - 1)
    )


def _nearest_neighbor_order(coords):
    n = len(coords)
    unvisited = set(range(1, n))
    order = [0]
    current = 0
    while unvisited:
        nxt = min(unvisited, key=lambda j: haversine_km(coords[current], coords[j]))
        order.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    return order


def _two_opt(order, coords):
    improved = True
    best = order[:]
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                new_order = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if _total_distance(new_order, coords) < _total_distance(best, coords):
                    best = new_order
                    improved = True
    return best


def optimize_stops(stops: list):
    """
    stops: list of dicts, each with at least {"name": str, "lat": float, "lon": float}
    Returns the same dicts reordered to minimize total travel distance,
    plus the estimated total distance in km.
    """
    valid_stops = [s for s in stops if s.get("lat") is not None and s.get("lon") is not None]
    if len(valid_stops) <= 2:
        return stops, 0.0

    coords = [(s["lat"], s["lon"]) for s in valid_stops]
    order = _nearest_neighbor_order(coords)
    order = _two_opt(order, coords)

    optimized = [valid_stops[i] for i in order]
    total_km = round(_total_distance(order, coords), 2)

    # append any stops without coordinates at the end, unordered
    leftovers = [s for s in stops if s not in valid_stops]
    return optimized + leftovers, total_km
