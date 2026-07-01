"""
DemandEstimationAgent
----------------------
Production version: an LLM (GPT-5.5 / Llama 3) call with structured
output extraction, reasoning over disaster reports / news feeds / SOS
messages to estimate affected population and required supply mix.

Prototype version: a deterministic rule-based estimator using
per-person relief guidelines, so the pipeline is fully runnable and
testable today. Swapping this function's internals for an LLM call
(prompted for structured JSON output) is a drop-in replacement --
the rest of the pipeline doesn't change.
"""

from graph.state import DisasterState

# Per-person relief planning ratios (simplified, based on common
# humanitarian relief guidelines)
PER_PERSON_REQUIREMENTS = {
    "drinking_water_liters": 3,   # liters/person/day
    "food_kits": 0.34,            # 1 food kit feeds ~3 people/day
    "medical_kits": 0.02,         # 1 medical kit per ~50 people
    "emergency_blankets": 0.5,    # 1 blanket per 2 people
}


def run(state: DisasterState) -> DisasterState:
    people = state.reported_affected_people

    required = {}
    for item, ratio in PER_PERSON_REQUIREMENTS.items():
        required[item] = round(people * ratio)

    state.required_supplies = required
    state.log(
        "DemandEstimationAgent",
        f"Estimated needs for {people} affected people in "
        f"{state.location_name} ({state.disaster_type}): {required}",
    )
    return state
