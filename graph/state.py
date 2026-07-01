"""
Shared state object passed between agent nodes.

In the production version (per the tech stack: LangGraph + Redis),
this dict would be the LangGraph 'state' object, persisted to Redis
between steps so the workflow can pause/resume across a session.
For this prototype, it's an in-memory dataclass that gets mutated
as it flows through the pipeline -- same shape, no external deps.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DisasterState:
    # --- input ---
    disaster_type: str
    location_name: str
    location: dict  # {"lat": float, "lon": float}
    reported_affected_people: int

    # --- populated by DemandEstimationAgent ---
    required_supplies: dict = field(default_factory=dict)

    # --- populated by InventoryCheckAgent ---
    inventory_status: dict = field(default_factory=dict)  # per warehouse: sufficient / short

    # --- populated by WarehouseSelectionAgent ---
    selected_warehouse: Optional[dict] = None
    selection_reason: str = ""

    # --- populated by RestockAgent ---
    restock_triggered: bool = False
    restock_details: Optional[dict] = None

    # --- populated by DroneAssignmentAgent ---
    assigned_drone: Optional[dict] = None
    assignment_reason: str = ""

    # --- log of every agent decision, for auditability ---
    trace: list = field(default_factory=list)

    def log(self, agent_name: str, message: str):
        self.trace.append(f"[{agent_name}] {message}")
