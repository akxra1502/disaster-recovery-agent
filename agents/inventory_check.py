"""
InventoryCheckAgent
--------------------
Production version: queries PostgreSQL for live warehouse inventory.
Prototype version: reads mock JSON, same interface.

Checks every warehouse against required_supplies and records whether
each one can fully satisfy the request.
"""

from graph.state import DisasterState


def run(state: DisasterState, warehouses: list) -> DisasterState:
    status = {}

    for wh in warehouses:
        shortfall = {}
        for item, needed_qty in state.required_supplies.items():
            available_qty = wh["inventory"].get(item, 0)
            if available_qty < needed_qty:
                shortfall[item] = needed_qty - available_qty

        status[wh["id"]] = {
            "name": wh["name"],
            "sufficient": len(shortfall) == 0,
            "shortfall": shortfall,
        }

    state.inventory_status = status
    state.log(
        "InventoryCheckAgent",
        f"Checked {len(warehouses)} warehouses against required supplies. "
        f"Results: {status}",
    )
    return state
