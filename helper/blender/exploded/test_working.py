import unittest

from helper._framework.discovery import registry


class TestCamera(unittest.TestCase):
    def test_camera(self):
        helper = registry().require("blender/exploded")
        result = helper.run()
        self.assertEqual(result["eye"], [1.15, -1.55, 1.85])
        self.assertEqual(result["spread"], 1)
        self.assertEqual(result["transparent"], False)
        with self.assertRaises(ValueError):
            helper.run(eye=[0, 0, 0])
        with self.assertRaises(ValueError):
            helper.run(margin=0.9)
