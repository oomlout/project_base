import unittest
from xml.etree import ElementTree as ET
from helper._framework.discovery import registry
from helper._framework.validation import read
from .working import width


class DrawerLabels(unittest.TestCase):
    def test_physical_sizes_and_footer(self):
        helper = registry().require("label/drawer")
        for sample, size in zip(helper.examples, (("38.1mm", "25.4mm"), ("76.2mm", "50.8mm"))):
            doc = ET.fromstring(helper.run(**read(sample)))
            self.assertEqual((doc.get("width"), doc.get("height")), size)
            words = doc.find(".//*[@id='bip39']")
            code = doc.find(".//*[@id='md5-6']")
            self.assertEqual(words.text, "benefit skate slight offer")
            self.assertEqual(code.text, "153943")
            occupied = sum(width(n.text, float(n.get("font-size"))) for n in (words, code))
            self.assertLessEqual(occupied, 33.001)

    def test_selection_and_text(self):
        reg = registry()
        self.assertEqual(reg.select("label", {})[0].key, "label/generic")
        helper = reg.select("label", {"label_style": "drawer"})[0]
        self.assertEqual(helper.key, "label/drawer")
        values = read(helper.examples[0])
        self.assertIn("A&amp;B", helper.run(**dict(values, primary="A&B")))
        for bad in ({"details": ["x"]*4}, {"primary": "M"*200}, {"word_count": 2}):
            with self.assertRaises(ValueError):
                helper.run(**dict(values, **bad))
