"""Compare or install portable files from this checkout into another project."""

import argparse
from pathlib import Path
import shutil

FILES = ("action_helper.py", "action_launch_documentation.bat", "helper/__init__.py", "helper/AGENTS.md")
FRAMEWORK = (
    "__init__.py",
    "discovery.py",
    "documentation.py",
    "validation.py",
    "testing.py",
    "browse.js",
    "style.css",
    "test_registry.py",
    "sync.py",
)
TEMPLATE = (
    "__init__.py",
    "helper.yaml",
    "notes.md",
    "working.py",
    "test_working.py",
    "examples/01_typical/input.yaml",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--apply", action="store_true", help="Overwrite only the listed portable files"
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    target = args.destination.resolve(strict=True)
    changed = False
    for name in (
        *FILES,
        *("helper/_framework/" + n for n in FRAMEWORK),
        *("helper/_template/" + n for n in TEMPLATE),
    ):
        source, dest = root / name, target / name
        if not dest.resolve().is_relative_to(target):
            raise ValueError(name)
        if dest.is_file() and dest.read_bytes() == source.read_bytes():
            continue
        print(name)
        changed = True
        if args.apply:
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(source, dest)
    return int(changed and not args.apply)


if __name__ == "__main__":
    raise SystemExit(main())
