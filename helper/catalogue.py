"""Select helpers from the project's source definitions, even before a build."""
from pathlib import Path

from part_details import build_part_id, load_definitions

ROOT = Path(__file__).resolve().parents[1]


def catalogue():
    records = {build_part_id(part): part for part in load_definitions(ROOT)}
    # Keep the standalone gallery examples available in an empty project.
    for example in [
        {"id": "example_plate", "shape": "plate"},
        {"id": "example_breakout_30x20", "shape": "breakout_board", "label_style": "drawer"},
        {"id": "example_breakout_offset_38_10x25_40", "shape": "breakout_board", "label_style": "drawer"},
    ]:
        records.setdefault(example["id"], example)
    return [dict(part, id=part_id) for part_id, part in records.items()]


def lookup(part_id):
    for part in catalogue():
        if part["id"] == part_id:
            return part
    raise ValueError(f"Unknown part {part_id}")
