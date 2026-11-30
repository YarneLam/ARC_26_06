"""Aggregate room loads for each corridor."""

from A4a.corridor_capacity.src.building import aggregate_occupancy, prepare_building


def analyse(model, room_occupancy, *, building=None):
    """Link rooms to corridors and sum the occupancy for each set of assigned rooms."""
    if building is None:
        building = prepare_building(model)
    return aggregate_occupancy(building, room_occupancy)
