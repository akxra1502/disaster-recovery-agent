"""
RestockAgent
-------------
Conditional node: only fires if the selected warehouse has a shortfall.
In production this would raise a restocking work order (e.g. write to
PostgreSQL + notify a logistics API). Here it simulates that by
producing the restock order details.
"""

from graph.state import DisasterState


def run(state: DisasterState) -> DisasterState:
    wh_id = state.selected_warehouse["id"]
    shortfall = state.inventory_status[wh_id]["shortfall"]

    if not shortfall:
        state.restock_triggered = False
        state.log("RestockAgent", "No shortfall detected; restock not required.")
        return state

    state.restock_triggered = True
    state.restock_details = {
        "warehouse_id": wh_id,
        "warehouse_name": state.selected_warehouse["name"],
        "items_needed": shortfall,
        "order_status": "RESTOCK_ORDER_CREATED",
    }
    state.log(
        "RestockAgent",
        f"Shortfall detected at {state.selected_warehouse['name']}: {shortfall}. "
        f"Restock order created.",
    )
    return state
