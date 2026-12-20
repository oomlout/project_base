import unittest
from xml.etree import ElementTree as ET

from helper._framework.discovery import registry
from helper._framework.validation import read


class TestHelper(unittest.TestCase):
    def test_example(self):
        helper = registry().require("dimension/plate")
        result = helper.run(**read(helper.examples[0]))
        self.assertIn("40 mm", result)
        self.assertIn("20 mm", result)
        with self.assertRaises(ValueError):
            helper.run(width=0, height=10)

    def test_a4_companion(self):
        run = registry().require("dimension/plate").run
        default = run(width=40, height=20)
        self.assertEqual(default, run(width=40, height=20, paper="standalone"))
        self.assertNotIn("297mm", default)
        sheet = ET.fromstring(run(width=40, height=20, paper="a4"))
        self.assertEqual((sheet.get("width"), sheet.get("height")), ("297mm", "210mm"))
        texts = {node.text for node in sheet.findall("{*}text")}
        self.assertTrue({"4:1", "153943", "benefit skate slight offer"}.issubset(texts))
        plate = sheet.find("{*}rect[@stroke-width='0.6']")
        self.assertEqual((plate.get("width"), plate.get("height")), ("160", "80"))
        line = sheet.find("{*}path[@class='extension']")
        self.assertEqual(line.get("stroke-width"), "0.23")
        self.assertEqual(line.get("d"), "M21 125.8L21 139.6")
        for width, height, scale in ((200, 100, "1:2"), (10, 20, "5:1")):
            large = ET.fromstring(run(width=width, height=height, paper="a4"))
            self.assertIn(scale, [t.text for t in large.findall("{*}text")])
        with self.assertRaises(ValueError):
            run(width=0.1, height=1000, paper="a4")
