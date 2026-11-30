# A4 — Corridor capacity analysis functions

ARCH06 · Architecture · OpenBIM Analysts

Our A2 use case asks whether the proposed corridors in Building 2608 can serve the expected occupancy of the spaces around them. These four functions follow the analysis blocks in our node-comply diagram. In Stage C, the architecture and fire-safety teams can use the outputs to check modeled pinch points and decide which routes need closer review. [A2 use case](../A2/README.md) · [Workflow diagram](BPMN.jpg) · [Complete tool, IDS and Excel reports](../A4a/README.md)

| Analysis block | Callable | JSON example |
| --- | --- | --- |
| Corridor flow capacity | [`corridor_width/src/main.py`](corridor_width/src/main.py) takes a local IFC model and returns corridor widths and narrowest cross-section locations in metres. | [Corridor widths](corridor_width/results/example/result.json) |
| Estimate space occupancy | [`room_occupancy/src/main.py`](room_occupancy/src/main.py) takes an IFC model and returns room load estimates, sources and data gaps. | [Room occupancy](room_occupancy/results/example/result.json) |
| Aggregate occupancy demand | [`corridor_occupancy/src/main.py`](corridor_occupancy/src/main.py) takes the IFC and the room occupancy data. It links rooms through doors and counts each room once per corridor. | [Corridor demand](corridor_occupancy/results/example/result.json) |
| Requirements met? | [`corridor_capacity_check/src/main.py`](corridor_capacity_check/src/main.py) takes the width and demand datasets. It joins them by corridor GlobalId and returns the reference width, shortfall and review status. | [Capacity check](corridor_capacity_check/results/example/result.json) |

The examples were generated together from the Team 08 Part D architectural IFC exported on 23 June 2026, with the defaults in [A4a/settings.py](../A4a/settings.py). They record the IFC export identity and use IFC GlobalIds to link corridors and rooms. A missing estimate or measurement stays visible in the output. Doorway inference, egress routing and actual clear width need review against the plan. The IFC stays local. See the [full tool notes](../A4a/README.md) for the references and assumptions.

## Run all four functions

From the repository root in PowerShell, pass the path to your local IFC:

```powershell
python -m pip install -r .\A4\requirements.txt
python .\A4\runall.py "C:\Models\building.ifc"
```

The runner opens the IFC once and writes four JSON files to a new folder under `A4/results/`. The width and room occupancy outputs are produced first. The corridor demand uses the room occupancy output, and the final check uses the width and demand outputs. Each capability exposes `analyse()` and can be imported from the repository root. The final check can also run on two previously saved JSON files after loading them as Python dictionaries.

For the original workbook or the single Corridor 2L segment, run [A4a/runall.py](../A4a/runall.py). [A4a run instructions](../A4a/README.md#run-it)
