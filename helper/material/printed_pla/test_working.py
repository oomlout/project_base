import unittest

from helper._framework.discovery import registry


class TestFinish(unittest.TestCase):
    def test_colour(self):
        helper = registry().require("material/printed_pla")
        self.assertEqual(helper.run()["rgb"], [0, 177, 183])
        self.assertEqual(helper.run()["metallic"], 0)
        self.assertEqual(helper.run()["roughness"], 0.4)
        self.assertEqual(helper.run(rgb=[255, 0, 0])["linear"], [1, 0, 0])
        with self.assertRaises(ValueError):
            helper.run(rgb=[256, 0, 1])
        with self.assertRaises(ValueError):
            helper.run(roughness=-1)
