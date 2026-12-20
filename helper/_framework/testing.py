"""Run local examples and tests explicitly. Docs never run them."""

import hashlib
from copy import deepcopy
import importlib
import json
import traceback
import unittest

from .validation import read, local


def write(path, text, check=False):
    content = text.replace("\r\n", "\n").encode()
    if path.exists() and path.read_bytes().replace(b"\r\n", b"\n") == content:
        return False
    if not check:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(content)
        temporary.replace(path)
    return True


def fingerprint(helper):
    directory = helper.directory
    root = directory.parents[2]
    files = [
        directory / name
        for name in ("working.py", "test_working.py", "helper.yaml", "notes.md")
    ]
    files.extend(local(root, p) for p in helper.data.get("dependencies", []))
    files.extend(directory.glob("*.py"))
    files.extend((root / "helper/_framework").glob("*.py"))
    files.extend(p for p in (directory / "examples").rglob("*") if p.is_file())
    if not helper.examples or any(not p.is_file() for p in files):
        return None
    digest = hashlib.sha256()
    for path in sorted(set(files)):
        relative = path.relative_to(root).as_posix()
        data = path.read_bytes()
        if path.suffix in {".py", ".md", ".yaml", ".json", ".svg", ".j2"}:
            data = data.replace(b"\r\n", b"\n")
        digest.update(relative.encode() + b"\0" + hashlib.sha256(data).digest())
    return digest.hexdigest()


def status(helper):
    value = fingerprint(helper)
    receipt = helper.directory / "verification.json"
    if not value:
        return "Incomplete"
    if not receipt.is_file():
        return "Untested"
    saved = json.loads(receipt.read_text(encoding="utf-8"))
    if saved.get("sha256") != value:
        return "Changed"
    return "Verified" if saved.get("passed") is True else "Failed"


def example(helper, path, refresh=False):
    values = read(path)
    result = helper.run(**deepcopy(values))
    preview = getattr(helper.module(), "preview", None)
    from_input = getattr(helper.module(), "preview_example", None)
    if preview or from_input:
        svg = from_input(values, result) if from_input else preview(result)
        if write(path.with_name("preview.svg"), svg, check=not refresh) and not refresh:
            raise AssertionError(f"Stale preview for {path}. Run examples --changed")
    return result


def test(helper):
    passed = False
    try:
        if not fingerprint(helper):
            raise ValueError("Missing source, example, test, notes or dependency")
        for path in helper.examples:
            example(helper, path)
        module = importlib.import_module(helper.module().__package__ + ".test_working")
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        report = unittest.TextTestRunner(verbosity=1).run(suite)
        passed = report.testsRun > 0 and report.wasSuccessful() and not report.skipped
    except Exception:
        traceback.print_exc()
    write(
        helper.directory / "verification.json",
        json.dumps({"sha256": fingerprint(helper), "passed": passed}, indent=2) + "\n",
    )
    return passed
