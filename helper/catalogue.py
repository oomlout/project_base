"""Example selection records. Replace this adapter in a new project."""


def catalogue():
    return [
        {"id": "example_plate", "shape": "plate"},
        {"id": "example_breakout_30x20", "shape": "breakout_board", "label_style": "drawer"},
        {"id": "example_breakout_offset_38_10x25_40", "shape": "breakout_board", "label_style": "drawer"},
    ]


def lookup(part_id):
    for part in catalogue():
        if part["id"] == part_id:
            return part
    raise ValueError(f"Unknown example {part_id}")
