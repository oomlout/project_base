"""Exercise the same publisher a fresh project receives, outside this checkout."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml


SOURCE = Path(__file__).resolve().parents[1]


class WorkshopTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name in ("working_ai.yaml", "working_showcase.py", "README.md", "README_AI.md",
                     "AGENTS.md", "action_generate_readmes.py", "readme_gallery.py",
                     "webserver/README.md", "config/part_details/README.md"):
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, dest)
        shutil.copytree(SOURCE / "showcase", self.root / "showcase")
        self.settings = self.root / "working_ai.yaml"
        self.cfg = yaml.safe_load(self.settings.read_bytes())

    def run_docs(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", *args], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result

    def save(self):
        self.settings.write_text(yaml.safe_dump(self.cfg), encoding="utf8")

    def test_first_design_and_override(self):
        self.run_docs("action_generate_readmes.py")
        self.run_docs("working_showcase.py", "--check")
        ident = "oobb_part_plate_basic_5_width_5_height_3_depth"
        folder = self.root / "parts" / ident
        for place in (self.root / "config/part_details" / ident, folder):
            place.mkdir(parents=True)
            (place / "working.yaml").write_text(
                "width: 5\nheight: 5\ndepth: 3\nfabrication: {form: plate, grid_mm: 15, edge_allowance_mm: 1}\n")
        viewer = "assembly/assembly_instructions.html"
        (folder / "assembly").mkdir()
        (folder / viewer).write_text("<html>Guide</html>")
        project = self.cfg["project"]
        project["title"] = "Frame plates"
        project["guide_site"] = "https://example.org/designs/"
        project["guide_routes"] = {f"parts/{ident}/{viewer}": "plate/"}
        project["links"].append(dict(label="Offline guide", path="parts/{id}/" + viewer))
        self.cfg["part"]["links"].append(dict(label="Offline guide", path=viewer))
        self.cfg["overrides"][ident] = {"use": "Raise the top deck."}
        self.save()
        self.run_docs("action_generate_readmes.py")
        self.assertIn("# Frame plates", (self.root / "README.md").read_text(encoding="utf8"))
        self.assertIn(ident, (self.root / "README_AI.md").read_text(encoding="utf8"))
        self.assertIn("Raise the top deck.", (folder / "README.md").read_text(encoding="utf8"))
        self.assertIn("74 × 74", (folder / "README.md").read_text(encoding="utf8"))
        for page in (self.root / "README.md", folder / "README.md"):
            self.assertIn("[Open assembly guide](https://example.org/designs/plate/)", page.read_text(encoding="utf8"))
        guide = folder / "README_AI.md"
        self.assertIn("Inspect its exact input record", guide.read_text(encoding="utf8"))
        (folder / "3dpr.scad").write_text("cube(1);")
        self.run_docs("working_showcase.py", "--check", ok=False)
        self.run_docs("action_generate_readmes.py")
        first = guide.read_bytes()
        self.assertIn(b"3dpr.scad", first)
        self.run_docs("action_generate_readmes.py")
        self.assertEqual(guide.read_bytes(), first)
        self.run_docs("working_showcase.py", "--check")

    def test_photo_order_and_missing_link(self):
        project = self.cfg["project"]
        for file in ("real.jpg", "scene.jpg", "scene.blend"):
            (self.root / file).write_bytes(b"fixture")
        project["photo"] = dict(alt="Photo", image="real.jpg", original="real.jpg")
        project["scene"] = dict(alt="Scene", image="scene.jpg", file="scene.blend", caption="Frame")
        self.save()
        self.run_docs("action_generate_readmes.py")
        text = (self.root / "README.md").read_text(encoding="utf8")
        self.assertLess(text.index("real.jpg"), text.index("scene.jpg"))
        project["links"].append(dict(label="Missing", path="missing.pdf"))
        self.save()
        failure = self.run_docs("working_showcase.py", ok=False)
        self.assertIn(b"missing.pdf", failure.stderr)
