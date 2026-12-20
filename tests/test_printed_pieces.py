from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import json

import yaml
import working_printed_pieces as pieces


def render(jobs, **kwargs):
    for job in jobs:
        Path(job["target"]).write_bytes(b"preview")


class IndexedPieces(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root/"parts"/"test_module"
        self.folder.mkdir(parents=True)
        self.specs = []
        self.specs.append(dict(index=1, role="left", source="3dpr_frame"))
        self.specs.append(dict(index=12, role="right", source="3dpr_frame"))
        self.parent = dict(id=self.folder.name, md5="e2809525744a4d37cca661218431934b", md5_6_alpha="8u5qt", md5_6="e28095",
                           short_code="kit", bip_39_3_word_underscore="tip_again_enable",
                           oobb_details=dict(printed_pieces=self.specs))
        (self.folder/"working.yaml").write_text(yaml.safe_dump(self.parent))
        for ext in ("scad", "stl"):
            (self.folder/f"3dpr_frame.{ext}").write_bytes(ext.encode())

    @patch.object(pieces, "render_jobs", render)
    def test_make_and_reorder(self):
        pieces.main(root=self.root)
        first = json.loads((self.folder/"pieces.json").read_bytes())
        second = pieces.publish(self.folder, reversed(self.specs))
        self.assertEqual(first, second[::-1])
        self.assertEqual(first[1]["links"]["bip"], "https://oom.lt/bip/tip_again_enable_trigger_12")
        self.assertEqual(first[1]["links"]["a"], "https://oom.lt/a/8u5qtj_12")
        self.assertEqual(first[1]["links"]["oomp"], "https://oom.lt/oomp/kit_12")
        for row in first:
            leaf = self.folder/row["folder"]
            self.assertEqual(yaml.safe_load((leaf/"piece.yaml").read_bytes()), row)
            self.assertEqual((leaf/"3dpr.stl").read_bytes(), b"stl")
            self.assertEqual((leaf/"3dpr.scad").read_bytes(), b"scad")
            self.assertEqual((leaf/"3dpr.png").read_bytes(), b"preview")
            self.assertIn(row["links"]["a"], (leaf/"README.md").read_text(encoding="utf8"))
            self.assertEqual(pieces.book_part(row, "https://github.com/org/project")["short_url"], row["links"]["a"])
        for error in ([self.specs[0]]*2, self.specs[:1], [dict(self.specs[0], role="other"),self.specs[1]]):
            with self.assertRaises(ValueError):
                pieces.publish(self.folder, error)

    def test_invalid_index_and_failed_export(self):
        for value in [0, -1, True, "1", 1.5]:
            with self.assertRaises(ValueError):
                pieces.links(self.parent, value)
        with self.assertRaises(ValueError):
            pieces.publish(self.folder, [dict(index=1, role="missing")])
        with patch.object(pieces, "render_jobs", side_effect=RuntimeError("render failed")):
            with self.assertRaises(RuntimeError):
                pieces.main(root=self.root)
        self.assertFalse((self.folder/"part_1").exists())

    @patch.object(pieces, "render_jobs", render)
    def test_single_piece_and_full_id_fallback(self):
        self.parent.pop("short_code")
        (self.folder/"working.yaml").write_text(yaml.safe_dump(self.parent))
        for ext in ("scad", "stl"):
            (self.folder/f"3dpr.{ext}").write_bytes(ext.encode())
        row, = pieces.publish(self.folder, [dict(index=1, role="plate", source="3dpr")])
        self.assertEqual(row["links"]["oomp"], "https://oom.lt/oomp/test_module_1")
