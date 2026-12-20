import unittest
from xml.etree import ElementTree as ET

from helper._framework.discovery import registry
from helper._framework.validation import read
from helper.catalogue import lookup


class TestBreakout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = registry().require("dimension/breakout_board")
        cls.samples = [read(p) for p in cls.helper.examples]

    def check_geometry(self, container, data, scale):
        outline = container.find("{*}rect[@rx]")
        self.assertAlmostEqual(float(outline.get("width")), data["width"]*scale)
        self.assertAlmostEqual(float(outline.get("height")), data["height"]*scale)
        self.assertAlmostEqual(float(outline.get("rx")), data["corner_radius"]*scale)
        x = float(outline.get("x"))
        top = float(outline.get("y"))
        holes = container.findall("{*}circle")
        self.assertEqual(len(holes), len(data["holes"]))
        for circle, (u, v) in zip(holes, data["holes"]):
            self.assertAlmostEqual((float(circle.get("cx"))-x)/scale, u)
            self.assertAlmostEqual((float(circle.get("cy"))-top)/scale, v)
            self.assertAlmostEqual(2*float(circle.get("r"))/scale, data["hole_diameter"])

    def test_same_plan_and_physical_check(self):
        self.assertEqual(len(self.samples), 4)
        for i, k in ((0, 5), (2, 4)):
            data, companion = self.samples[i:i+2]
            self.assertEqual(dict(data, paper="a4"), companion)
            part = lookup(data["part_id"])
            self.assertEqual(registry().select("dimension", part)[0].key, self.helper.key)
            focused = ET.fromstring(self.helper.run(**data))
            sheet = ET.fromstring(self.helper.run(**companion))
            self.assertEqual((sheet.get("width"), sheet.get("height")), ("297mm", "210mm"))
            group = "{*}g[@id='mounting-plan']"
            self.assertEqual(ET.tostring(focused.find(group)), ET.tostring(sheet.find(group)))
            self.assertIsNone(focused.find("{*}g[@id='board-profile']"))
            profile = sheet.find("{*}g[@id='board-profile']")
            bores = profile.findall("{*}clipPath/{*}circle")
            self.assertEqual([[float(c.get("cx")), float(c.get("cy"))] for c in bores], data["holes"])
            self.check_geometry(focused.find(group), data, k)
            origin = focused.find(".//{*}g[@id='coordinate-origin']/{*}circle")
            board = focused.find(group).find("{*}rect")
            self.assertAlmostEqual(float(origin.get("cx")), float(board.get("x")))
            self.assertAlmostEqual(float(origin.get("cy")), float(board.get("y")))
            self.check_geometry(sheet, data, 1)
            ids = [node.get("id") for node in sheet.iter() if node.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            texts = {node.text for node in sheet.findall(".//{*}text")}
            self.assertTrue({"1:1", f"{k}:1", "MD5-6", "BIP39", "NTS", "(0,0)",
                             "ABSOLUTE HOLE COORDINATES", "(0,0) upper left  ·  +X right  ·  +Y down"} <= texts)
            rows = [n.text for n in sheet.findall("{*}text") if 92 < float(n.get("y")) < 122]
            for j, (u, v) in enumerate(data["holes"]):
                self.assertEqual(rows[4*j:4*j+4],
                                 [f"H{j+1}", f"{u:.2f}", f"{v:.2f}", f"{data['hole_diameter']:.2f}"])
            expected = ({"24", "14", "4 × Ø3.2 THRU", "DF0479"} if i == 0 else
                        {"29.21", "16.51", "3.81", "2 × Ø2.7 THRU", "95A7DD"})
            self.assertTrue(expected <= texts)

    def test_table_uses_input_order_and_kicad_top_origin(self):
        data = self.samples[3]
        svg = ET.fromstring(self.helper.run(**data))
        self.check_geometry(svg.find("{*}g[@id='mounting-plan']"), data, 4)
        cells = [n.text for n in svg.findall("{*}text") if 92 < float(n.get("y")) < 122]
        self.assertEqual(cells, ["H1", "3.81", "20.32", "2.70", "H2", "33.02", "3.81", "2.70"])

    def test_invalid_or_unsafe_geometry(self):
        for changes in (
            {"holes": [[1.65, 1.65], [27, 17]]},  # clears straight edges but clips the corner
            {"holes": [[3, 3], [3, 3]]},
            {"holes": [[3, 3], [4, 4]]},
            {"holes": [[3, 3], [3, 17]]},
            {"holes": [[3, 3], [27, 17], [3, 17]]},
            {"holes": [[3, 3], [float("nan"), 17]]},
            {"holes": [[3, 3], [True, 17]]},
            {"holes": [[3, 3], [27]]},
            {"holes": [[10, 9], [20, 11]]},
            {"height": 12, "corner_radius": 6},
            {"hole_diameter": 0},
            {"paper": "letter"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.helper.run(**dict(self.samples[0], **changes))
