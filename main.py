"""
Disaster Resource Allocation & Drone Delivery Agent -- Prototype Demo
=======================================================================

Simulates the end-to-end decision pipeline described in the problem
statement: given a disaster event, the system estimates affected
population needs, checks warehouse inventories, selects the optimal
warehouse, triggers restocking if needed, and assigns a suitable drone.

Run:
    python3 main.py
"""

import json
from graph.state import DisasterState
from graph.orchestrator import run_pipeline


def load_json(path):
    with open(path) as f:
        return json.load(f)


def print_report(state: DisasterState):
    print("\n" + "=" * 70)
    print(f"DISASTER EVENT: {state.disaster_type.upper()} — {state.location_name}")
    print(f"Reported affected people: {state.reported_affected_people}")
    print("=" * 70)

    print("\n[1] Estimated Required Supplies")
    for item, qty in state.required_supplies.items():
        print(f"    - {item.replace('_', ' ')}: {qty}")

    print("\n[2] Warehouse Inventory Check")
    for wh_id, info in state.inventory_status.items():
        status = "SUFFICIENT" if info["sufficient"] else f"SHORTFALL {info['shortfall']}"
        print(f"    - {info['name']} ({wh_id}): {status}")

    print("\n[3] Warehouse Selected")
    print(f"    -> {state.selected_warehouse['name']} ({state.selected_warehouse['id']})")
    print(f"       Reason: {state.selection_reason}")

    print("\n[4] Restock Decision")
    if state.restock_triggered:
        print(f"    -> RESTOCK TRIGGERED: {state.restock_details}")
    else:
        print("    -> No restock needed")

    print("\n[5] Drone Assignment")
    if state.assigned_drone:
        print(f"    -> {state.assigned_drone['id']} assigned")
        print(f"       Reason: {state.assignment_reason}")
    else:
        print(f"    -> NO DRONE ASSIGNED — {state.assignment_reason}")

    print("\n[Full Agent Trace]")
    for line in state.trace:
        print(f"    {line}")
    print("=" * 70 + "\n")


def main():
    warehouses = load_json("data/warehouses.json")
    drones = load_json("data/drones.json")

    # Sample disaster scenarios -- in production these would come from
    # an incoming SOS feed / disaster report ingested by the LLM agent

    # Scenario A: large-scale flood -- exceeds single-drone capacity,
    # demonstrates the system correctly flagging a fallback need
    scenario_a = DisasterState(
        disaster_type="flood",
        location_name="Bhavani Riverside Settlement",
        location={"lat": 11.4470, "lon": 77.6840},
        reported_affected_people=1200,
    )
    result_a = run_pipeline(scenario_a, warehouses, drones)
    print_report(result_a)

    # Scenario B: small isolated village cut off by a landslide --
    # light enough payload for a single drone, demonstrates a full
    # successful assignment
    scenario_b = DisasterState(
        disaster_type="landslide",
        location_name="Kotagiri Hillside Hamlet",
        location={"lat": 11.4200, "lon": 76.8600},
        reported_affected_people=5,
    )
    result_b = run_pipeline(scenario_b, warehouses, drones)
    print_report(result_b)


if __name__ == "__main__":
    main()
