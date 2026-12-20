"""Render a self-contained fixture without OOMP, a CAD backend or project data."""
import argparse
from pathlib import Path
import shutil

from helper._framework.discovery import ROOT
from helper._framework.validation import read
from helper.blender import pipeline


def write_plate(path):
    vertices = [(x, y, z) for z in (0, 6) for y in (-10, 10) for x in (-20, 20)]
    lines = ["solid plate"]
    for a, b, c, d in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
                       (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)):
        for face in ((a, b, c), (a, c, d)):
            lines.extend(["facet normal 0 0 0", "outer loop"])
            for index in face:
                lines.append("vertex %d %d %d" % vertices[index])
            lines.extend(["endloop", "endfacet"])
    path.write_text("\n".join(lines + ["endsolid plate", ""]))


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=True)
    write_plate(folder / "plate.stl")
    source = Path(__file__).with_name("example.yaml")
    shutil.copyfile(source, folder / "working.yaml")
    return read(source)


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    update = kwargs.get("update_previews", False)
    folder = root / "build/blender/example"
    part = prepare(folder)
    pipeline.publish([(folder, part)], root=root)
    output = folder / "three_d_model"
    from working_printed_pieces import render_jobs
    jobs = []
    jobs.append({
        "objects": [[str(folder / "plate.stl"), "teal", [0, 0, 0], [0, 0, 0]]],
        "target": str(output / "printed.png"),
        "size": 320,
    })
    render_jobs(jobs, root=root)
    if update:
        images = {
            "studio": "render",
            "top": "render_top",
            "exploded": "render_exploded",
            "printed": "printed",
        }
        for name, stem in images.items():
            preview = ROOT / "helper/blender" / name / "examples/01_typical/preview.png"
            shutil.copyfile(output / (stem + ".png"), preview)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update-previews", action="store_true")
    main(**vars(parser.parse_args()))
