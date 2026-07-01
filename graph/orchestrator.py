"""
Orchestrator
-------------
This is a lightweight stand-in for a LangGraph StateGraph. It defines
the same node sequence and conditional edge (restock only fires on
shortfall) that the production graph will use. Once LangGraph is
available in the deployment environment, each `run()` function here
becomes a graph node registered with `.add_node(...)`, and this
function's control flow becomes `.add_edge(...)` / `.add_conditional_edges(...)`
calls -- the agent logic itself does not need to change.
"""

from graph.state import DisasterState
from agents import demand_estimation, inventory_check, warehouse_selection, restock, drone_assignment


def run_pipeline(state: DisasterState, warehouses: list, drones: list) -> DisasterState:
    state = demand_estimation.run(state)
    state = inventory_check.run(state, warehouses)
    state = warehouse_selection.run(state, warehouses)

    # conditional edge: only invoke RestockAgent if the selected
    # warehouse actually has a shortfall
    wh_id = state.selected_warehouse["id"]
    if state.inventory_status[wh_id]["shortfall"]:
        state = restock.run(state)
    else:
        state.log("Orchestrator", "Skipping RestockAgent (no shortfall).")

    state = drone_assignment.run(state, drones)
    return state
