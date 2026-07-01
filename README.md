# AI Agent for Disaster Resource Allocation and Drone Delivery

## Problem Statement

Natural disasters (floods, earthquakes, cyclones) frequently damage road
networks, delaying ground-based relief delivery. Drones can bypass these
obstacles for last-mile delivery, but coordinating *which* warehouse to
draw from, *whether* it has enough stock, *when* to restock, and *which*
drone to assign is currently a manual, slow process.

This project is an autonomous multi-agent system that automates that
decision chain: **estimate need → check inventory → select warehouse →
trigger restock if needed → assign drone.**

## Architecture

Designed as a multi-agent pipeline, based on the following stack:

| Component        | Tool                  | Purpose                          |
|-------------------|------------------------|-----------------------------------|
| Agent Framework   | LangGraph              | Multi-agent orchestration         |
| LLM               | GPT-5.5 / Llama 3      | Reasoning and structured extraction |
| RAG               | LangChain              | Knowledge retrieval               |
| Vector Database   | FAISS                  | SOP and document search           |
| Memory            | Redis                  | Session and workflow state        |
| Database          | PostgreSQL             | Warehouses, requests, inventory   |

**Pipeline (5 agent nodes):**

```
DemandEstimationAgent → InventoryCheckAgent → WarehouseSelectionAgent
                                                        │
                                          (conditional edge: shortfall?)
                                                        │
                                                 RestockAgent (optional)
                                                        │
                                              DroneAssignmentAgent
```

## Current Status: Working Prototype (logic layer)

This repo currently implements the **full decision-making logic** of the
pipeline in pure Python — every agent node runs and produces real,
testable output. It is *not yet* wired to LangGraph/GPT-5.5/Redis/Postgres
because those require API keys and infrastructure not yet provisioned.
What's here now is the load-bearing part of the system:

- ✅ 5 agent nodes, each independently testable
- ✅ Shared state object passed through the pipeline (same shape as a
  LangGraph state would use)
- ✅ Conditional branching (restock only triggers on shortfall) —
  the pattern that becomes a LangGraph conditional edge
- ✅ Real distance-based warehouse selection (haversine)
- ✅ Real payload/range-constrained drone assignment
- ✅ Full decision trace/audit log per run
- ✅ Runs end-to-end on mock warehouse + drone data, two scenarios

**Not yet done (next steps):**
- [ ] Swap `DemandEstimationAgent`'s rule-based estimator for an actual
      GPT-5.5/Llama 3 call with structured JSON output (drop-in — the
      function signature doesn't change)
- [ ] Register each agent as a LangGraph node; replace `orchestrator.py`'s
      manual control flow with `add_node` / `add_conditional_edges`
- [ ] Move state persistence to Redis so a session survives across steps
- [ ] Replace mock JSON warehouse/drone data with PostgreSQL
- [ ] Add a FAISS-backed RAG layer for SOP lookup (e.g. "what's the
      protocol for medical kit prioritization in floods?")
- [ ] Real drone routing (currently assumes a straight-line flight path)

## Run it

```bash
python3 main.py
```

No API keys or external services required — runs fully offline on mock
data. Sample output includes two scenarios: a large-scale flood (shows
the system correctly flagging that no single drone can carry the load)
and a small isolated landslide-affected group (shows a full successful
warehouse + drone assignment).

## Project Structure

```
disaster-relief-agent/
├── main.py                        # runnable demo, two sample scenarios
├── graph/
│   ├── state.py                   # shared pipeline state (→ LangGraph state)
│   └── orchestrator.py            # wires agents into a graph (→ LangGraph graph)
├── agents/
│   ├── demand_estimation.py       # → will call GPT-5.5/Llama 3
│   ├── inventory_check.py         # → will query PostgreSQL
│   ├── warehouse_selection.py     # distance + stock optimal selection
│   ├── restock.py                 # conditional restock order agent
│   └── drone_assignment.py        # payload/range constrained assignment
└── data/
    ├── warehouses.json            # mock inventory (→ PostgreSQL)
    └── drones.json                # mock fleet data
```
