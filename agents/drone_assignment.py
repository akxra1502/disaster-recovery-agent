"""
DroneAssignmentAgent
----------------------
Picks the best available drone based at (or nearest to) the selected
warehouse: must be 'available', have enough range to reach the
disaster location, and enough payload capacity for the estimated
supply weight. Prefers the smallest drone that still satisfies both
constraints (efficient allocation, keeps larger drones free).
"""

from graph.state import DisasterState
from agents.warehouse_selection import haversine_km

# Rough weight estimates per unit, in kg, used to size payload
UNIT_WEIGHT_KG = {
    "drinking_water_liters": 1.0,   # 1L ~ 1kg
    "food_kits": 2.5,
    "medical_kits": 1.5,
    "emergency_blankets": 0.8,
}


def estimate_payload_kg(required_supplies: dict) -> float:
    return round(sum(
        qty * UNIT_WEIGHT_KG.get(item, 1.0)
        for item, qty in required_supplies.items()
    ), 1)


def run(state: DisasterState, drones: list) -> DisasterState:
    wh = state.selected_warehouse
    dist_km = haversine_km(state.location, wh["location"])
    payload_kg = estimate_payload_kg(state.required_supplies)

    fleet_here = [d for d in drones if d["base_warehouse"] == wh["id"]]

    eligible = [
        d for d in fleet_here
        if d["status"] == "available"
        and d["max_range_km"] >= dist_km
        and d["max_payload_kg"] >= payload_kg
    ]

    if not eligible:
        state.assigned_drone = None
        state.assignment_reason = (
            f"No eligible drone at {wh['name']} for {payload_kg}kg payload "
            f"over {round(dist_km,1)}km. Multi-trip or ground transport fallback needed."
        )
        state.log("DroneAssignmentAgent", state.assignment_reason)
        return state

    # Prefer smallest sufficient drone (efficient use of fleet)
    best = sorted(eligible, key=lambda d: d["max_payload_kg"])[0]
    state.assigned_drone = best
    state.assignment_reason = (
        f"{best['id']} selected — payload capacity {best['max_payload_kg']}kg "
        f">= required {payload_kg}kg, range {best['max_range_km']}km >= {round(dist_km,1)}km"
    )
    state.log("DroneAssignmentAgent", state.assignment_reason)
    return state
