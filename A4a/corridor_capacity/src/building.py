"""Compose the whole-building workflow from reusable corridor analyses."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import re

from ifcopenshell.util.element import get_container
from shapely.errors import GEOSException

from ...settings import (
    BR18_ROOM_USE, DOCUMENTED_ROOM_LOADS, EXTRA_CORRIDOR_GUIDS, VERIFIED_CORRIDOR_ROOM_GUIDS,
)
from .connections import containing_storey, explicit_door_spaces, space_footprints, storey_door_links
from .main import compare_width, room_loads, space_label, summarize_room_loads
from .occupancy import REVIEW, is_reference_area, load_reference
from .width import corridor_width_measurement


CORRIDOR_WORDS = re.compile(
    r"(?<!\w)(?:corridors?|hallways?|korridor(?:er)?|gang|gangareal|fordelingsgang|flugtvejsgang)(?!\w)",
    re.IGNORECASE,
)
CIRCULATION_LABELS = {"circulation", "circulation area", "circulation space"}


@dataclass
class StoreyInputs:
    storey: object
    spaces: dict
    corridor_guids: list
    doors: list
    footprints: dict
    missing_footprints: list


@dataclass
class BuildingInputs:
    model: dict
    spaces: dict
    corridor_guids: set
    floors: list
    explicit_links: dict
    corridors_without_storey: list
    doors_without_storey: list


def model_identity(model):
    header = model.header.file_name
    return {
        "ifc_header_name": header.name,
        "ifc_export_timestamp": header.time_stamp,
        "schema": model.schema_identifier,
    }


def eligible_spaces(model):
    return {space.GlobalId: space for space in model.by_type("IfcSpace") if not is_reference_area(space)}


def is_corridor(space):
    return any(
        CORRIDOR_WORDS.search(label or "") or " ".join((label or "").split()).casefold() in CIRCULATION_LABELS
        for label in (space.LongName, space.Name, space.ObjectType)
    )


def storey_name(storey):
    return storey.Name or storey.LongName or "Unnamed storey"


def prepare_building(model, *, extra_corridor_guids=None):
    extra = set(EXTRA_CORRIDOR_GUIDS if extra_corridor_guids is None else extra_corridor_guids)
    spaces = eligible_spaces(model)
    if extra - spaces.keys():
        raise ValueError("A configured corridor GUID does not match an eligible space in this IFC.")
    corridors = {guid for guid, space in spaces.items() if guid in extra or is_corridor(space)}

    spaces_by_storey = defaultdict(dict)
    space_storeys = {}
    for guid, space in spaces.items():
        storey = containing_storey(space)
        spaces_by_storey[storey][guid] = space
        space_storeys[guid] = storey

    explicit_links = explicit_door_spaces(model)
    doors_by_storey = defaultdict(list)
    for door in model.by_type("IfcDoor"):
        storey = get_container(door, ifc_class="IfcBuildingStorey")
        if storey is None:
            related = {space_storeys.get(guid) for guid in explicit_links.get(door.GlobalId, ())}
            if len(related) == 1:
                storey = next(iter(related))
        doors_by_storey[storey].append(door)

    floors = []
    for storey in sorted(model.by_type("IfcBuildingStorey"), key=lambda level: (level.Elevation or 0, storey_name(level))):
        floor_spaces = spaces_by_storey[storey]
        floor_corridors = sorted(
            corridors.intersection(floor_spaces), key=lambda guid: (space_label(floor_spaces[guid]), guid),
        )
        footprints, missing = space_footprints(floor_spaces) if floor_corridors else ({}, [])
        floors.append(StoreyInputs(storey, floor_spaces, floor_corridors, doors_by_storey[storey], footprints, missing))

    return BuildingInputs(
        model_identity(model), spaces, corridors, floors, explicit_links,
        sorted(corridors.intersection(spaces_by_storey[None])),
        sorted(door.GlobalId for door in doors_by_storey[None]),
    )


def width_for_corridor(geometry):
    if geometry is None:
        return {"minimum_m": None, "issue": "Missing usable corridor floor footprint"}
    try:
        width = corridor_width_measurement(geometry[0])
    except GEOSException:
        return {"minimum_m": None, "issue": "Could not section the corridor floor footprint"}
    if width["minimum_m"] is None:
        width["issue"] = "No supported opposing-edge cross-section"
    elif width["measured_components"] < width["components"]:
        width["issue"] = "One or more disconnected footprint components could not be measured"
    return width


def measure_corridors(building):
    corridors = {}
    for floor in building.floors:
        for guid in floor.corridor_guids:
            space = floor.spaces[guid]
            corridors[guid] = {
                "corridor_guid": guid,
                "corridor": space_label(space),
                "space_number": space.Name,
                "storey_guid": floor.storey.GlobalId,
                "storey": storey_name(floor.storey),
                "width": width_for_corridor(floor.footprints.get(guid)),
            }
    return {"model": building.model, "corridors": corridors}


def estimate_room_loads(model, *, spaces=None, room_ids=None, room_uses=None, documented_loads=None):
    spaces = eligible_spaces(model) if spaces is None else spaces
    room_ids = spaces.keys() if room_ids is None else room_ids
    room_uses = BR18_ROOM_USE if room_uses is None else room_uses
    documented_loads = DOCUMENTED_ROOM_LOADS if documented_loads is None else documented_loads
    reference = load_reference()
    densities = reference["occupancy_densities"]
    if set(room_uses.values()) - densities.keys():
        raise ValueError("BR18_ROOM_USE must use a category in br18_reference.json.")
    rooms = room_loads(model, spaces, room_ids, densities, room_uses, documented_loads)
    return {
        "model": model_identity(model),
        "rooms": {room["room_guid"]: room for room in rooms},
        "occupancy_reference": reference["occupancy_source"],
    }


def connect_corridors(building, route_rooms):
    if route_rooms.keys() - building.corridor_guids:
        raise ValueError("A configured corridor GUID does not match an eligible space in this IFC.")

    corridors = {}
    storeys = []
    for floor in building.floors:
        links, unlocated = {}, []
        if floor.corridor_guids:
            links, unlocated = storey_door_links(
                floor.doors, floor.spaces, floor.footprints, set(floor.corridor_guids), building.explicit_links,
            )
        for guid in floor.corridor_guids:
            linked_doors = sorted(links[guid], key=lambda link: link["door_guid"])
            assignment = route_rooms.get(guid)
            if assignment is None:
                linked_rooms = {link["adjacent_space_guid"] for link in linked_doors if link["adjacent_space_guid"]}
                assigned = linked_rooms - building.corridor_guids
            else:
                assigned = set(assignment)
                if assigned - floor.spaces.keys() or assigned.intersection(building.corridor_guids):
                    raise ValueError(f"Route rooms for {space_label(floor.spaces[guid])} must be non-corridor spaces on its storey.")
            corridors[guid] = {
                "corridor_guid": guid,
                "corridor": space_label(floor.spaces[guid]),
                "storey": storey_name(floor.storey),
                "room_assignment": "verified_room_list" if assignment is not None else "inferred_direct_rooms",
                "assigned_room_guids": sorted(assigned),
                "door_links": linked_doors,
            }
        storeys.append({
            "storey_guid": floor.storey.GlobalId,
            "storey": storey_name(floor.storey),
            "space_count": len(floor.spaces),
            "door_count": len(floor.doors),
            "corridors_found": len(floor.corridor_guids),
            "spaces_without_usable_footprint": floor.missing_footprints,
            "unlocated_door_guids": unlocated,
        })
    return corridors, storeys


def sum_corridor_loads(building, assignments, occupancy):
    if building.model != occupancy["model"]:
        raise ValueError("The room occupancy results refer to a different IFC export.")
    room_counts = Counter(guid for row in assignments.values() for guid in row["assigned_room_guids"])
    rooms_by_guid = occupancy["rooms"]
    corridors = {}
    for guid, assignment in assignments.items():
        rooms = []
        for room_guid in assignment["assigned_room_guids"]:
            room = rooms_by_guid.get(room_guid)
            if room is None:
                room = {
                    "room_guid": room_guid,
                    "room": space_label(building.spaces[room_guid]),
                    "status": REVIEW,
                    "detail": "The occupancy dataset has no record for this connected room.",
                }
            rooms.append({**room, "appears_in_multiple_corridors": room_counts[room_guid] > 1})
        rooms.sort(key=lambda room: (room["room"], room["room_guid"]))
        corridors[guid] = {**assignment, "rooms": rooms, **summarize_room_loads(rooms)}
    return {"model": building.model, "corridors": corridors}


def aggregate_occupancy(building, occupancy, *, route_rooms=None):
    assignments, _ = connect_corridors(
        building, VERIFIED_CORRIDOR_ROOM_GUIDS if route_rooms is None else route_rooms,
    )
    return sum_corridor_loads(building, assignments, occupancy)


def check_capacity(widths, demand, *, references=None):
    if widths["model"] != demand["model"]:
        raise ValueError("The corridor widths and occupancy demand refer to different IFC exports.")
    if widths["corridors"].keys() != demand["corridors"].keys():
        raise ValueError("The corridor widths and occupancy demand contain different corridor GUIDs.")
    reference = load_reference() if references is None else references
    corridors = {}
    for guid, measurement in widths["corridors"].items():
        row = demand["corridors"][guid]
        width = measurement["width"]
        capacity = compare_width(
            width["minimum_m"],
            {key: row[key] for key in ("known_room_load_people", "rooms_missing_occupancy_guids")},
            row["room_assignment"] == "verified_room_list" and "issue" not in width,
            reference,
        )
        required = capacity["required_width_for_known_load_m"]
        shortfall = None
        if width["minimum_m"] is not None and required is not None:
            shortfall = round(max(0, required[1] - width["minimum_m"]), 6)
        corridors[guid] = {**measurement, "capacity": capacity, "width_shortfall_m": shortfall}

    return {
        "model": widths["model"],
        "corridors": corridors,
        "references": {
            "common_access_width": {**reference["common_access_width"], "minimum_m": float(reference["common_access_width"]["minimum_m"])},
            "assembly_route_width": {**reference["assembly_route_width"], "metres_per_person": float(reference["assembly_route_width"]["metres_per_person"])},
        },
    }


def analyse(model, *, extra_corridor_guids=None, route_rooms=None, room_uses=None, documented_loads=None):
    """Return corridor results, room evidence, and model coverage by storey."""
    building = prepare_building(model, extra_corridor_guids=extra_corridor_guids)
    widths = measure_corridors(building)
    assignments, storeys = connect_corridors(
        building, VERIFIED_CORRIDOR_ROOM_GUIDS if route_rooms is None else route_rooms,
    )
    room_ids = {guid for row in assignments.values() for guid in row["assigned_room_guids"]}
    occupancy = estimate_room_loads(
        model, spaces=building.spaces, room_ids=room_ids, room_uses=room_uses, documented_loads=documented_loads,
    )
    demand = sum_corridor_loads(building, assignments, occupancy)
    checks = check_capacity(widths, demand)
    by_storey = defaultdict(list)
    corridors = []
    for guid, measurement in widths["corridors"].items():
        row = demand["corridors"][guid]
        corridors.append({
            **measurement,
            "room_assignment": row["room_assignment"],
            "capacity": checks["corridors"][guid]["capacity"],
            "door_links": row["door_links"],
            "rooms": row["rooms"],
        })
        by_storey[measurement["storey_guid"]].append(measurement["width"])

    for storey in storeys:
        floor_widths = by_storey[storey["storey_guid"]]
        storey["corridors_with_width"] = sum(width["minimum_m"] is not None for width in floor_widths)
        coverage = "No corridor space identified"
        if floor_widths:
            coverage = "Width coverage incomplete" if any("issue" in width for width in floor_widths) else "Corridors screened"
        storey["coverage_status"] = coverage

    return {
        "scope": "whole_ifc",
        "model": building.model,
        "storeys": storeys,
        "corridors": corridors,
        "corridors_without_storey_guids": building.corridors_without_storey,
        "doors_without_storey_guids": building.doors_without_storey,
        "references": {**checks["references"], "occupancy": occupancy["occupancy_reference"]},
        "limitations": [
            "Corridor coverage relies on modeled, identifiable IfcSpace records with storey membership.",
            "Automatic width screens facing edges in the floor footprint. Verify reported bottlenecks, branches and clear widths on the plan.",
            "The default load is from directly connected rooms. Verify upstream flows, alternative exits and cross-storey assignments separately.",
            "A room can serve multiple corridors. Avoid adding per-corridor occupant totals.",
            "The Annex 4 width rate is a screening scenario. Confirm its applicability for each route.",
        ],
    }
