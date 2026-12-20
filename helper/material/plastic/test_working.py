import unittest

from helper._framework.discovery import registry


class TestFinish(unittest.TestCase):
    def test_colour(self):
        helper = registry().require("material/plastic")
        self.assertEqual(helper.run()["rgb"], [249, 191, 12])
        self.assertEqual(helper.run()["metallic"], 0)
        self.assertEqual(helper.run()["roughness"], 0.33)
        self.assertEqual(helper.run(rgb=[255, 0, 0])["linear"], [1, 0, 0])
        with self.assertRaises(ValueError):
            helper.run(rgb=[256, 0, 1])
        with self.assertRaises(ValueError):
            helper.run(roughness=-1)
