import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from action_generate_readmes import generate, START, END


class ReadmeTests(unittest.TestCase):
    def test_links_distinguish_accepted_parts_from_candidates(self):
        from readme_gallery import gallery
        with TemporaryDirectory() as tmp:
            norm = Path(tmp)
            pres = norm/"presentation"
            (pres/"images").mkdir(parents=True)
            (pres/"previews").mkdir()
            (norm/"oomp").mkdir()
            (norm/"oomp/matches.json").write_text(
                '[{"reference":"J1","oomp_id":"header_15","status":"interface only"}]')
            (pres/"bom.csv").write_text(
                "item,marking,status,oomp\nHeader,15 pins,interface model,header_15\n"
                "MCU,Chip,manual candidate,ic_chip\nLED,,unknown,\n")
            (pres/"images/pcb_front.png").write_bytes(b"full")
            (pres/"previews/pcb_front.webp").write_bytes(b"preview")
            (pres/"images/extra view.png").write_bytes(b"more")
            text = gallery(norm, "oomp_normalized/")
            self.assertIn('href="oomp_normalized/presentation/images/pcb_front.png"',text)
            self.assertIn('src="oomp_normalized/presentation/previews/pcb_front.webp"',text)
            self.assertIn("extra%20view.png", text)
            self.assertEqual(text.count("https://oom.lt/"), 2)
            self.assertIn("(https://oom.lt/header_15) (J1) | Matched", text)
            self.assertIn("(https://oom.lt/ic_chip) | Candidate — unverified", text)
            self.assertNotIn("pcb_back",text)

    def test_reference_map_does_not_promote_proposed_matches(self):
        from readme_gallery import component_table
        with TemporaryDirectory() as tmp:
            norm = Path(tmp)
            (norm/"oomp").mkdir()
            (norm/"oomp/matches.json").write_text(
                '{"references":{"R1":{"accepted":true,"oomp_id":"resistor_1"},'
                '"R2":{"accepted":false,"proposed_oomp_id":"resistor_2"}}}')
            text = component_table(norm)
            self.assertIn("(https://oom.lt/resistor_1) (R1) | Matched", text)
            self.assertIn("(https://oom.lt/resistor_2) (R2) | Candidate — unverified", text)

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
