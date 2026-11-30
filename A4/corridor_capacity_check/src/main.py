"""Check the corridor widths against the references for the known load."""

from A4a.corridor_capacity.src.building import check_capacity


def analyse(corridor_widths, corridor_occupancy):
    """Join two datasets by corridor GlobalId and return the shortfall and review status."""
    return check_capacity(corridor_widths, corridor_occupancy)
