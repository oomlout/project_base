import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from action_generate_readmes import generate, START, END


class ReadmeTests(unittest.TestCase):
    def test_refresh_is_repeatable_and_keeps_manual_notes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(f"# Project\n{START}\n{END}\nEnd notes\n")
            source = root / "config/part_details/example"
            source.mkdir(parents=True)
            (source / "working.yaml").write_text("title: Example\n")
            folder = root / "parts/example"
            folder.mkdir(parents=True)
            (folder / "working.yaml").write_text("id: example\n")
            (folder / "README.md").write_text("Existing scope\n")
            generate(root)
            overview = folder / "README.md"
            notes = folder / "README_AI.md"
            self.assertIn("Existing scope", overview.read_text())
            self.assertIn("config/part_details/example/working.yaml", notes.read_text(encoding="utf-8"))
            self.assertNotIn("board_reference.pdf", overview.read_text())
            presentation = folder / "oomp_normalized/presentation"
            presentation.mkdir(parents=True)
            (presentation / "board_reference.pdf").write_bytes(b"pdf")
            (presentation / "contact_sheet.png").write_bytes(b"png")
            generate(root, only="example")
            first = overview.read_bytes()
            self.assertIn(b"oomp_normalized/presentation/board_reference.pdf", first)
            self.assertIn(b"oomp_normalized/presentation/contact_sheet.png", first)
            self.assertIn(b"End notes", (root / "README.md").read_bytes())
            generate(root)
            self.assertEqual(overview.read_bytes(), first)
            (presentation / "board_reference.pdf").unlink()
            generate(root)
            self.assertNotIn(b"board_reference.pdf", overview.read_bytes())

    def test_plain_cad_part(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("config/part_details/sample","parts/sample"):
                folder = root / directory
                folder.mkdir(parents=True)
                (folder / "working.yaml").write_text("title: Sample\n")
            (folder / "true.step").write_bytes(b"step")
            generate(root)
            self.assertIn(b"(true.step)", (folder / "README.md").read_bytes())
            self.assertTrue((folder / "README_AI.md").is_file())
