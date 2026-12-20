"""Choose a demonstration only. No catalogue or CAD installation is required."""

from pathlib import Path
import re

from . import jack, resistor, labels


def action(sample):
    if sample == "labels":
        return labels.draw()
    folder, draw = {"socket": ("01_socket", jack.draw),
                    "resistor": ("02_resistor", resistor.draw)}[sample]
    source = Path(__file__).parent / "examples" / folder / "view.path"
    edges = source.read_text(encoding="ascii").strip()
    if not re.fullmatch(r"(?:[ML][0-9.]+ [0-9.]+)+", edges):
        raise ValueError("Expected projected line segments on the A4 page")
    return draw(edges)


def preview(result):
    return result
