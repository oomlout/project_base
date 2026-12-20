"""Optional print proof with PNGs for visual review. Run after updating examples."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from helper._framework.discovery import registry
from helper._framework.testing import example
from helper._framework.validation import read
from helper.dimension.a4_examples.build import export_pdf


def main():
    helper = registry().require("dimension/breakout_board")
    destination = helper.directory / "proofs"
    pairs = {}
    for source in helper.examples:
        example(helper, source)
        values = read(source)
        mode = values.pop("paper", "standalone")
        pair = pairs.setdefault(values["part_id"], {"values": values})
        if values != pair["values"] or mode in pair:
            raise ValueError(f"Review the matching inputs for {source}")
        pair[mode] = source.with_name("preview.svg")
    if not pairs or any("a4" not in p or "standalone" not in p for p in pairs.values()):
        raise ValueError("Each example needs a standalone and A4 input")
    with TemporaryDirectory() as d:
        tmp = Path(d)
        pdf = tmp / "breakout_boards.pdf"
        export_pdf([p["a4"] for p in pairs.values()], pdf)
        subprocess.run(["pdftoppm", "-scale-to", "1400", "-png", str(pdf),
                        str(tmp / "sheet")], check=True)
        for index, pair in enumerate(pairs.values(), 1):
            subprocess.run(["inkscape", str(pair["standalone"]), "--export-area-page",
                            "--export-width=1200",
                            "--export-filename=" + str(tmp / f"focused-{index}.png")], check=True)
        destination.mkdir(exist_ok=True)
        for path in tmp.iterdir():
            if path.is_file() and path.suffix in {".png", ".pdf"}:
                (destination / path.name).write_bytes(path.read_bytes())
    print(destination)


if __name__ == "__main__":
    main()
