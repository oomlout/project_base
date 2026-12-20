"""Run the real two-instance smoke test with OOMP_BLENDER_TEST=1."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from helper.blender import pipeline
from helper.blender.example import prepare
from working_printed_pieces import render_jobs


class TestBlender(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "test assembly"
        self.folder.mkdir()
        self.part = prepare(self.folder)
        self.config = self.part["blender"]

    def test_recipe(self):
        job = pipeline.job(part=self.part, folder=self.folder)
        self.assertNotEqual(job["objects"][0]["surface"], job["objects"][1]["surface"])
        self.assertEqual(job["views"]["render_top"]["eye"], [0, 0, 1])
        self.assertEqual(job["views"]["render_exploded"]["spread"], 1)
        self.config["objects"].pop()
        with self.assertRaisesRegex(ValueError, "separate objects"):
            pipeline.job(part=self.part, folder=self.folder)

    def test_registry_selection_and_glb(self):
        self.part["helpers"] = {
            "blender": "blender/printed",
            "material": "material/steel",
        }
        self.part["blender"] = {
            "source": "plate.stl",
        }
        settings = pipeline.job(part=self.part, folder=self.folder)
        self.assertTrue(settings["views"]["render"]["transparent"])
        self.assertEqual(settings["objects"][0]["surface"], pipeline.material("steel"))
        # A glTF input must keep imported materials unless overridden explicitly.
        (self.folder / "reference.glb").touch()
        del self.part["helpers"]
        self.part["blender"]["source"] = "reference.glb"
        settings = pipeline.job(part=self.part, folder=self.folder)
        self.assertIsNone(settings["objects"][0]["surface"])

    def test_inactive_and_validation(self):
        self.part["run_blender"] = False
        with patch("subprocess.run") as run:
            pipeline.publish([(self.folder, self.part), (self.folder, {})])
            run.assert_not_called()
        for bad in ("../plate.stl", "missing.glb"):
            self.config["objects"][0]["source"] = bad
            with self.assertRaises(ValueError):
                pipeline.job(part=self.part, folder=self.folder)
        with self.assertRaises(ValueError):
            pipeline.material("blender/top")

    def test_preserve_outputs_on_failure(self):
        target = self.folder / "three_d_model/render.png"
        target.parent.mkdir()
        target.write_bytes(b"previous")
        with patch("shutil.which", return_value="blender"), patch("subprocess.run") as run:
            run.return_value.returncode = 1
            with self.assertRaises(RuntimeError):
                pipeline.publish([(self.folder, self.part)], root=self.folder)
        self.assertEqual(target.read_bytes(), b"previous")

    @unittest.skipUnless(os.getenv("OOMP_BLENDER_TEST"), "Opt in to the Blender executable test")
    def test_render(self):
        import struct

        output = self.folder / "three_d_model"
        pipeline.publish([(self.folder, self.part)], root=self.folder)
        self.assertTrue((output / "working.blend").stat().st_size)
        images = set()
        for view in self.config["views"]:
            data = (output / (view + ".png")).read_bytes()
            self.assertEqual(struct.unpack(">II", data[16:24]), (480, 320))
            images.add(data)
        self.assertEqual(len(images), 3)
        jobs = []
        jobs.append({
            "objects": [[str(self.folder / "plate.stl"), "teal", [0, 0, 0], [0, 0, 0]]],
            "target": str(output / "printed.png"),
            "size": 320,
        })
        render_jobs(jobs, root=self.folder)
        self.assertEqual((output / "printed.png").read_bytes()[25], 6)
        with patch("subprocess.run") as run:
            render_jobs(jobs, root=self.folder)
            run.assert_not_called()
