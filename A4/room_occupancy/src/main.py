"""Estimate room occupancy from the IFC and the configured reference values."""

from A4a.corridor_capacity.src.building import estimate_room_loads


def analyse(model):
    """Return occupancy estimates and data gaps keyed by room GlobalId."""
    return estimate_room_loads(model)
