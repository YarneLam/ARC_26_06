"""Run the four ARCH06 capabilities and write one set of JSON results."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import ifcopenshell

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from A4.corridor_capacity_check.src.main import analyse as check_capacity
from A4.corridor_occupancy.src.main import analyse as aggregate_occupancy
from A4.corridor_width.src.main import analyse as measure_widths
from A4.room_occupancy.src.main import analyse as estimate_occupancy
from A4a.corridor_capacity.src.building import prepare_building
from A4a.settings import MODEL_PATH


def run_analyses(model):
    building = prepare_building(model)
    widths = measure_widths(model, building=building)
    room_loads = estimate_occupancy(model)
    corridor_loads = aggregate_occupancy(model, room_loads, building=building)
    return {
        "corridor_width": widths,
        "room_occupancy": room_loads,
        "corridor_occupancy": corridor_loads,
        "corridor_capacity_check": check_capacity(widths, corridor_loads),
    }


def save_results(results, results_dir):
    results_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    with TemporaryDirectory(prefix=".a4-", dir=results_dir) as temp:
        staging = Path(temp)
        run_name = f"run-{timestamp}-{staging.name.removeprefix('.a4-')}"
        pending = staging / run_name
        pending.mkdir()
        for name, result in results.items():
            content = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
            (pending / f"{name}.json").write_text(content + "\n", encoding="utf-8")
        return pending.rename(results_dir / run_name)


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, help="Local IFC path. Defaults to A4a/settings.py.")
    parser.add_argument("--results-dir", type=Path, default=folder / "results", help="Folder for JSON runs.")
    args = parser.parse_args()
    model_path = args.model
    if model_path is None:
        if not MODEL_PATH.strip():
            parser.error("Set MODEL_PATH in A4a/settings.py or pass a local IFC path.")
        model_path = folder.parent / "A4a" / MODEL_PATH
    if not model_path.is_file():
        parser.error(f"IFC file not found: {model_path}")

    try:
        model = ifcopenshell.open(model_path)
        result_dir = save_results(run_analyses(model), args.results_dir)
    except (ifcopenshell.Error, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"A4 analysis failed: {error}\n")
    print(f"Four JSON results saved to {result_dir.resolve()}")


if __name__ == "__main__":
    main()
