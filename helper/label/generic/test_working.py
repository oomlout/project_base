import unittest

from helper._framework.discovery import registry
from helper._framework.validation import read


class TestHelper(unittest.TestCase):
    def test_example(self):
        helper = registry().require("label/generic")
        result = helper.run(**read(helper.examples[0]))
        self.assertIn("PLATE 40 x 20", result)
        self.assertIn(">153943</text>", result)
        self.assertIn(">benefit skate slight offer</text>", result)
        self.assertIn(">153943</text>", helper.run(text="New title", part_id="example_plate"))
        self.assertIn("&amp;", helper.run(text="A&B"))
