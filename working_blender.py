"""Render only parts that opt in through their Blender mapping."""
import argparse
from pathlib import Path

from helper._framework.discovery import ROOT
from helper._framework.validation import read
from helper.blender.pipeline import publish


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    selected = kwargs.get("filter") or ""
    records = (
        (path.parent, read(path))
        for path in sorted((root / "parts").glob("*/working.yaml"))
        if selected in path.parent.name and b"blender:" in path.read_bytes()
    )
    publish(records, **kwargs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    main(**vars(parser.parse_args()))
