import unittest
from xml.etree import ElementTree as ET

from helper._framework.discovery import registry
from helper.dimension.a4 import tangent_inset, GAP
from math import hypot


class TestSheets(unittest.TestCase):
    def setUp(self):
        self.helper = registry().require("dimension/a4_examples")

    def test_gallery_only(self):
        self.assertIsNone(registry().select("dimension", {"shape": "socket"})[0])
        self.assertEqual(registry().select("dimension", {"shape": "plate"})[0].key,
                         "dimension/plate")
        with self.assertRaises(ValueError):
            self.helper.run(sample="../other")

    def test_printed_views(self):
        for sample, required in [
            ("socket", {"5:1", "Ø8.0 arcs", "6.8", "M8 × 1", "10D621", "awkward rain feel"}),
            ("resistor", {"100:1", "1.60 ±0.10", "0.45 ±0.10", "01B", "01AFAB", "accuse later wise"}),
        ]:
            doc = ET.fromstring(self.helper.run(sample=sample))
            self.assertEqual(doc.get("viewBox"), "0 0 297 210")
            self.assertEqual((doc.get("width"), doc.get("height")), ("297mm", "210mm"))
            texts = {node.text for node in doc.findall("{*}text")}
            self.assertTrue((required | {"MD5-6", "BIP39", "NTS"}).issubset(texts))
            self.assertTrue(any(len(node.get("d")) > 600 for node in doc.findall("{*}path")))
        for r in (20, 25):
            self.assertAlmostEqual(hypot(r, tangent_inset(r)+GAP)-r, GAP)

    def test_label_proof(self):
        doc = ET.fromstring(self.helper.run(sample="labels"))
        ids = [n.get("id") for n in doc.iter() if n.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        for i, (words, code) in enumerate((("awkward rain feel", "10D621"),
                                           ("accuse later wise", "01AFAB"))):
            for size in ("3x2", "1_5x1"):
                prefix = f"label-{i}-{size}-"
                for field, value in (("bip39", words), ("md5-6", code)):
                    self.assertEqual(doc.find(f".//*[@id='{prefix}{field}']").text, value)
