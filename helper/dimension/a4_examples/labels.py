"""Actual-size comparison of both drawer formats."""

from helper._framework.discovery import registry
from helper.dimension.a4 import Sheet
from helper.label.drawer.working import identity
from . import jack, resistor


def draw():
    drawer = registry().require("label/drawer")
    parts = [
        dict(part_id=jack.PART, heading="CONNECTOR", package="DC POWER JACK", primary="2 pin",
             details=["2.1 mm x 5.5 mm | panel mount", "DC-022B"]),
        dict(part_id=resistor.PART, heading="RESISTOR", package="0603", primary="1 kOhm",
             details=["0603WAF1001T5E", "LCSC C21190"]),
    ]
    sheet = Sheet()
    sheet.caption(12, 16, "OOMP Electronics")
    sheet.text(12, 29, "Drawer labels", 7.5, bold=True)
    sheet.symbol(269, 11)
    sheet.text(285, 29, "A4  ·  1:1  ·  mm", 4, mono=True, anchor="end")
    sheet.rule(6, 36, 291, 36)
    sheet.rule(6, 55, 291, 55)
    sheet.rule(6, 122, 291, 122)
    sheet.rule(6, 189, 291, 189)
    sheet.rule(98, 36, 98, 189)
    sheet.rule(207, 36, 207, 189)
    sheet.caption(12, 47.5, "Part")
    sheet.caption(114.4, 47.5, "76.2 × 50.8 mm")
    sheet.caption(230, 47.5, "38.1 × 25.4 mm")
    for i, values in enumerate(parts):
        code, phrase = identity(values["part_id"], 3)
        cy = 88.5 + 67*i
        sheet.text(12, cy-6, ("Panel mount DC socket", "0603 chip resistor")[i], 4.6, bold=True)
        sheet.text(12, cy+2, phrase, 3.85, mono=True)
        sheet.text(12, cy+10, code, 4.4, mono=True, bold=True)
        for size, x, w, h in (("3x2", 114.4, 76.2, 50.8), ("1_5x1", 230, 38.1, 25.4)):
            y = cy-h/2
            svg = drawer.run(**values, word_count=3, size=size)
            group = svg[svg.index("<g "):svg.rindex("</g>")+4]
            group = group.replace('id="', f'id="label-{i}-{size}-')
            sheet.elements.append(f'<g transform="translate({x} {y})">{group}</g>')
            sheet.rect(x, y, w, h, 0.18)
    sheet.text(12, 198, "Print at actual size. The fine outlines mark the label edges.", 3.6)
    sheet.text(285, 198, "1 OF 1", 3.6, mono=True, anchor="end")
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">'
            '<rect width="297" height="210" fill="white"/>' + "\n".join(sheet.elements) +
            '<rect x="6" y="6" width="285" height="198" rx="3" stroke="black" stroke-width="1.058" fill="none"/></svg>')
