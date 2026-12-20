import unittest

from helper._framework.discovery import registry
from helper._framework.validation import read


@unittest.skipIf(__package__ == "helper._template", "Copy the template first")
class TestHelper(unittest.TestCase):
    def test_example(self):
        helper = registry().require(
            __package__.removeprefix("helper.").replace(".", "/")
        )
        result = helper.run(**read(helper.examples[0]))
        self.assertIn("PLATE 40 x 20", result)
        self.assertIn("&amp;", helper.run(text="A&B"))
