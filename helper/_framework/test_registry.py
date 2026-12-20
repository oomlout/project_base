import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .discovery import Registry, ROOT
from .documentation import generate_documentation
from .validation import validate, read
from .testing import status


class TestRegistry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        dest = self.root / "helper"
        dest.mkdir()
        (dest / "project.yaml").write_text("name: Example")
        for name, rule in [
            ("generic", "{default: true}"),
            ("special", "{fields: {kind: [box]}}"),
            ("unique", "{ids: [one]}"),
        ]:
            directory = dest / "shape" / name
            shutil.copytree(ROOT / "helper/_template", directory)
            yaml = directory / "helper.yaml"
            yaml.write_text(yaml.read_text().replace("match: {}", "match: " + rule))
            (directory / "working.py").write_text(
                'raise RuntimeError("should never import")'
            )
        self.index = Registry(self.root)

    def test_selection(self):
        part = {"id": "one", "kind": "box"}
        self.assertEqual(self.index.select("shape", part)[1], "exact")
        self.assertEqual(
            self.index.select("shape", dict(part, helpers={"shape": "shape/generic"}))[
                1
            ],
            "explicit",
        )
        self.assertEqual(self.index.select("shape", {"kind": "box"})[1], "family")
        self.assertEqual(self.index.select("shape", {})[1], "default")
        self.assertIsNone(self.index.select("other", {})[0])
        with self.assertRaises(ValueError):
            self.index.select("shape", {"helpers": {"shape": "../bad"}})
        self.index["shape/special"].data["match"] = {"ids": ["one"]}
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            self.index.select("shape", part)

    def test_metadata_only_and_check(self):
        with patch(
            "helper._framework.discovery.import_module", side_effect=AssertionError
        ):
            changes = generate_documentation(self.root, check=True)
            self.assertTrue(changes)
            self.assertFalse((self.root / "helper/documentation.html").exists())
            self.assertEqual(changes, generate_documentation(self.root))
            self.assertFalse(generate_documentation(self.root, check=True))
            self.assertEqual(status(self.index["shape/special"]), "Untested")
            directory = self.root / "helper/shape/special"
            for page in ("reference.md", "documentation.html", "../../documentation.json"):
                content = (directory / page).read_text(encoding="utf-8")
                self.assertIn("helper/shape/special/working.py", content)
                self.assertNotIn(str(self.root), content)
            path = self.root / "helper/shape/special/helper.yaml"
            path.write_text("title: a\ntitle: b")
            with self.assertRaises(ValueError):
                read(path)

    def test_verification_changes(self):
        import json
        from .testing import fingerprint

        helper = self.index["shape/special"]
        receipt = helper.directory / "verification.json"
        for passed, name in [(False, "Failed"), (True, "Verified")]:
            receipt.write_text(
                json.dumps({"sha256": fingerprint(helper), "passed": passed})
            )
            self.assertEqual(status(helper), name)
        helper.examples[0].write_text("text: changed")
        self.assertEqual(status(helper), "Changed")
        helper.examples[0].unlink()
        self.assertEqual(status(helper), "Incomplete")

    def test_bounds(self):
        schema = {"a": {"type": "number", "min": 1, "max": 3}}
        for value in (0, True, float("nan"), 4, "1"):
            with self.assertRaises(ValueError):
                validate(schema, {"a": value})
        for values in ({}, {"a": 2, "extra": 1}):
            with self.assertRaises(ValueError):
                validate(schema, values)
        self.assertEqual(validate(schema, {"a": 1}), {"a": 1})
