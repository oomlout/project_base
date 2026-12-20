"""Project inputs must survive population and reach downstream consumers."""
import importlib.util
import sys
import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from helper import catalogue
from part_details import build_part_id, create_definition, load_definitions


PROJECT = Path(__file__).resolve().parents[1]


class PartDefinitionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(chdir(self.root))
        self.writer = Mock()
        helpers = SimpleNamespace(build_oomp_id=build_part_id, write_extras=self.writer)
        self.enterContext(patch.dict(sys.modules, {"oomp_populate_helper": helpers}))
        spec = importlib.util.spec_from_file_location("population", PROJECT / "working_oomp_populate.py")
        self.populate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.populate)

    def test_empty_project_has_no_python_starter(self):
        self.populate.main()
        self.writer.assert_called_once_with([])

    def test_discovery_and_updated_measurements_reach_cad_and_helpers(self):
        source = create_definition(self.root, {
            "taxonomy_1": "Test Part", "oobb_type": "plate", "width": 3, "height": 4,
            "depth": 6, "oobb_details": {"run_solidcraft": "working_scad"},
        })
        create_definition(self.root, {"taxonomy_1": "bearing"})
        self.populate.main()
        bearing, plate = self.writer.call_args.args[0]
        self.assertNotIn("oobb_details", bearing)
        self.assertEqual(plate["oobb_details"]["depth"], 6)

        with source.open("a") as handle:
            handle.write("dimensions_mm: {pitch: 2.54, centres: [[0, 0], [5.08, 0]]}\n")
            handle.write("drawing_reference: 'rev B, page 3'\n")
        saved = source.read_bytes()
        with patch.object(catalogue, "ROOT", self.root):
            record = catalogue.lookup("test_part")
        for _ in range(2):
            self.populate.main()
            details = self.writer.call_args.args[0][1]["oobb_details"]
            self.assertEqual(details["dimensions_mm"], record["dimensions_mm"])
            self.assertEqual(details["dimensions_mm"]["pitch"], 2.54)
            self.assertEqual(details["drawing_reference"], "rev B, page 3")
            self.assertTrue(details["run_scad"])
            self.assertEqual(details["run_solidcraft"], "working_scad")
            self.assertNotIn("oobb_details", details)
            self.assertEqual(source.read_bytes(), saved)

    def test_invalid_definition_blocks_all_writes(self):
        create_definition(self.root, {"taxonomy_1": "bearing"})
        target = create_definition(self.root, {"taxonomy_1": "wheel"})
        for content, error in [
            ("- wheel", "mapping"),
            ("taxonomy_1: gear", "folder gear"),
            ("taxonomy_1: ../wheel", "taxonomy_1"),
            ("taxonomy_1: wheel\ntaxonomy_16: extra", "taxonomy_16"),
            ("taxonomy_1: wheel\noobb_details: [2]", "oobb_details"),
            ("taxonomy_1: wheel\noobb_type: plate\nrun_scad: 'false'", "run_scad"),
            ("taxonomy_1: [", "working.yaml"),
        ]:
            with self.subTest(content=content):
                target.write_text(content)
                with self.assertRaisesRegex(ValueError, error):
                    self.populate.main()
                self.writer.assert_not_called()

    def test_config_and_legacy_can_coexist_but_cannot_share_an_id(self):
        create_definition(self.root, {"taxonomy_1": "bearing"})
        manual = self.root / "working_manual.yaml"
        manual.write_text("options: [{taxonomy_1: Wheel}]")
        self.assertEqual([build_part_id(p) for p in load_definitions(self.root)], ["bearing", "wheel"])
        with self.assertRaisesRegex(ValueError, "working_manual.yaml"):
            create_definition(self.root, {"taxonomy_1": "wheel"})
        manual.write_text("options: [{taxonomy_1: Bearing}]")
        with self.assertRaisesRegex(ValueError, "working_manual.yaml"):
            self.populate.main()
        self.writer.assert_not_called()
