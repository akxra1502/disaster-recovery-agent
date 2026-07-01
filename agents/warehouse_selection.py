"""
WarehouseSelectionAgent
-------------------------
Selects the optimal warehouse: prioritizes warehouses that can fully
meet supply requirements, then picks the closest one by great-circle
distance to the disaster location. If none are fully sufficient, picks
the warehouse with the smallest shortfall (closest match) and flags it
for restocking downstream.
"""

import math
from graph.state import DisasterState


def haversine_km(loc1: dict, loc2: dict) -> float:
    R = 6371.0
    lat1, lon1 = math.radians(loc1["lat"]), math.radians(loc1["lon"])
    lat2, lon2 = math.radians(loc2["lat"]), math.radians(loc2["lon"])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def run(state: DisasterState, warehouses: list) -> DisasterState:
    candidates = []
    for wh in warehouses:
        dist = haversine_km(state.location, wh["location"])
        info = state.inventory_status[wh["id"]]
        candidates.append({
            "warehouse": wh,
            "distance_km": round(dist, 1),
            "sufficient": info["sufficient"],
            "shortfall_items": len(info["shortfall"]),
        })

    # Priority 1: fully sufficient warehouses, closest first
    sufficient = sorted(
        [c for c in candidates if c["sufficient"]],
        key=lambda c: c["distance_km"],
    )

    if sufficient:
        best = sufficient[0]
        state.selected_warehouse = best["warehouse"]
        state.selection_reason = (
            f"Fully stocked and nearest at {best['distance_km']} km"
        )
    else:
        # Priority 2: fewest shortfall items, then closest
        fallback = sorted(
            candidates,
            key=lambda c: (c["shortfall_items"], c["distance_km"]),
        )[0]
        state.selected_warehouse = fallback["warehouse"]
        state.selection_reason = (
            f"No warehouse fully stocked; nearest partial match at "
            f"{fallback['distance_km']} km with {fallback['shortfall_items']} short item(s)"
        )

    state.log("WarehouseSelectionAgent",
               f"Selected {state.selected_warehouse['name']} — {state.selection_reason}")
    return state
