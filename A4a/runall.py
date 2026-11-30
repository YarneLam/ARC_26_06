"""Local runner adapted from timmcginley/node-comply-template."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from A4a.corridor_capacity.src.building import analyse as analyse_building
from A4a.corridor_capacity.src.excel_report import save_excel
from A4a.corridor_capacity.src.main import analyse as analyse_segment
from A4a.settings import MODEL_PATH


def save_result(result, results_dir):
    content = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = Path(tempfile.mkdtemp(prefix=f"run-{timestamp}-", dir=results_dir))
    output = run_dir / "result.json"
    output.write_text(content + "\n", encoding="utf-8")
    return output


def run_analyses(model, results_dir=None, *, segment=False):
    destination = (
        Path(__file__).resolve().parent / "corridor_capacity" / "results"
        if results_dir is None else Path(results_dir) / "corridor_capacity"
    )
    analyse = analyse_segment if segment else analyse_building
    result = analyse(model)
    output = save_result(result, destination)
    print(f"corridor_capacity: Result saved to: {output.resolve()}")
    workbook = save_excel(result, output.with_name("corridor_capacity.xlsx"))
    print(f"corridor_capacity: Excel saved to: {workbook.resolve()}")
    return {"corridor_capacity": output}


def main():
    parser = argparse.ArgumentParser(description="Run the A4 corridor-capacity analysis on a local IFC.")
    parser.add_argument("model", nargs="?", type=Path, help="IFC path. Defaults to MODEL_PATH in settings.py.")
    parser.add_argument("--results-dir", type=Path, help="Optional root folder for analysis outputs.")
    parser.add_argument("--segment", action="store_true", help="Check only the configured segment instead of the whole IFC.")
    args = parser.parse_args()
    if args.model is None:
        if not MODEL_PATH.strip():
            parser.error("Set MODEL_PATH in settings.py or pass an IFC path.")
        args.model = Path(__file__).resolve().parent / MODEL_PATH
    if not args.model.is_file():
        parser.error(f"IFC file not found: {args.model}")

    import ifcopenshell

    try:
        model = ifcopenshell.open(args.model)
        run_analyses(model, args.results_dir, segment=args.segment)
    except (ifcopenshell.Error, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"A4 analysis failed: {error}\n")


if __name__ == "__main__":
    main()
