from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from webserver import create_app
from webserver.services import parts_repository


class PreloadTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plate = self.root / "parts" / "plate"
        self.plate.mkdir(parents=True)
        (self.plate / "working.yaml").write_text("name: Plate\nmd5_6: abc123\n")
        (self.plate / "notes.txt").write_text("Old text")
        (self.plate / "label_oomp.pdf").write_bytes(b"%PDF-label")
        Image.new("RGB", (480, 320)).save(self.plate / "image.png")
        (self.root / "config_ui.yaml").write_text(
            f"image_serving:\n  cache_dir: '{self.root.as_posix()}/cache'\n"
        )
        self.app = create_app({"TESTING": True, "REPO_ROOT": self.root})
        self.cache = self.app.config["PARTS_CACHE"]
        self.client = self.app.test_client()

    def test_first_request_uses_preloaded_listings_files_and_images(self):
        self.assertEqual(set(self.cache.catalogue().rows), {"explore", "short_names"})
        for size in (108, 216):
            self.assertTrue(list((self.root / "cache").rglob(f"w{size}-h{size}-*")))
        with (
            patch.object(parts_repository, "populate_part_assets", side_effect=AssertionError),
            patch.object(parts_repository, "sort_parts", side_effect=AssertionError),
            patch("webserver.catalogue.render_template", side_effect=AssertionError),
            patch("webserver.services.image_derivatives.Image.open", side_effect=AssertionError),
        ):
            for url in ("/explore", "/short_names", "/parts/plate", "/parts/plate/viewer-data",
                        "/parts/plate/image/image.png?w=108&h=108"):
                with self.client.get(url) as response:
                    self.assertEqual(response.status_code, 200, url)
            self.assertEqual(self.client.get("/id/abc123").location, "/parts/plate")
        self.assertTrue(all("numbered_slots" not in f for f in self.cache.get_part_with_assets("plate")["files"]))

    def test_cached_forms_keep_session_tokens_separate_and_respect_mount_path(self):
        tokens = []
        for client in (self.client, self.app.test_client()):
            html = client.get("/explore").get_data(as_text=True)
            with client.session_transaction() as session:
                token = session["csrf_token"]
            self.assertIn(f'name="csrf_token" value="{token}"', html)
            self.assertFalse(any(previous in html for previous in tokens))
            tokens.append(token)
        page = self.client.get("/explore", base_url="http://example.test/catalogue/")
        self.assertIn(b'href="/catalogue/parts/plate"', page.data)
        self.assertNotIn(b"/catalogue/parts/plate", self.client.get("/explore").data)

    def test_changed_file_refreshes_preview_even_when_file_count_is_unchanged(self):
        (self.plate / "notes.txt").write_text("Updated notes")
        self.assertEqual(self.cache.reload_changed().changed, 1)
        self.assertIn(b"Updated notes", self.client.get("/parts/plate").data)
        self.assertEqual(self.cache.reload_changed().changed, 0)

    def test_edit_and_removal_invalidate_both_listings(self):
        metadata = self.plate / "working.yaml"
        metadata.write_text("name: Updated <plate>\nmd5_6: xyz123\n")
        self.cache.reload_part("plate")
        for url in ("/explore", "/short_names"):
            self.assertIn(b"Updated &lt;plate&gt;", self.client.get(url).data)
        self.assertEqual(self.client.get("/id/xyz123").location, "/parts/plate")
        metadata.unlink()
        self.assertEqual(self.cache.reload_changed().removed, 1)
        for url in ("/explore", "/short_names"):
            self.assertNotIn(b"Updated &lt;plate&gt;", self.client.get(url).data)
        self.assertEqual(self.client.get("/parts/plate").status_code, 404)
