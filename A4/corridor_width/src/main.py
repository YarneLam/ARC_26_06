"""Measure each corridor's floor-space width."""

from A4a.corridor_capacity.src.building import measure_corridors, prepare_building


def analyse(model, *, building=None):
    """Return measured widths and cross-section coordinates in metres, keyed by corridor GlobalId."""
    if building is None:
        building = prepare_building(model)
    return measure_corridors(building)
