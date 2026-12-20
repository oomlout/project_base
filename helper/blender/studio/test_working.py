import unittest

from helper._framework.discovery import registry


class TestCamera(unittest.TestCase):
    def test_camera(self):
        helper = registry().require("blender/studio")
        result = helper.run()
        self.assertEqual(result["eye"], [0.69, -0.28, 1])
        self.assertEqual(result["spread"], 0)
        self.assertEqual(result["transparent"], False)
        with self.assertRaises(ValueError):
            helper.run(eye=[0, 0, 0])
        with self.assertRaises(ValueError):
            helper.run(margin=0.9)
