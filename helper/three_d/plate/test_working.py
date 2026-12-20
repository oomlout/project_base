import unittest

from helper._framework.discovery import registry
from helper._framework.validation import read


class TestHelper(unittest.TestCase):
    def test_example(self):
        helper = registry().require("three_d/plate")
        result = helper.run(**read(helper.examples[0]))
        self.assertEqual(result["vertices"][6], [40, 20, 5])
        self.assertEqual(len(result["faces"]), 6)
