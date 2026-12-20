"""A working A4 guide. Reserve linework space first and scale the plate uniformly."""

from helper.dimension.a4 import Sheet, fit_scale, ratio, OUTLINE, DETAIL, GUIDE, AXIS
from oomp_labels import digest_for, printed_codes


def draw(width, height, part_id):
    sheet = Sheet()
    sheet.rule(208, 6, 208, 170)
    sheet.rule(208, 85, 291, 85)
    sheet.caption(11, 14, "Plate outline")
    scale = fit_scale(width, height, 164, 110)
    w, h = width * scale, height * scale
    if min(w, h) < 3:
        raise ValueError("Use an enlarged detail for this aspect ratio")
    x, y = 101 - w/2, 84 - h/2
    sheet.rect(x, y, w, h)
    sheet.horizontal(x, x+w, y+h, y+h+14, f"{width:g}")
    sheet.vertical(y, y+h, x+w, x+w+15, f"{height:g}")

    sheet.caption(213, 14, "Line weights")
    for i, (name, weight) in enumerate((
        ("Outline", OUTLINE), ("Detail", DETAIL), ("Dimension", GUIDE), ("Centre", AXIS)
    )):
        at = 25 + i*10
        if weight == AXIS:
            sheet.axis(214, at, 238, at)
        else:
            sheet.line(214, at, 238, at, weight)
        sheet.text(243, at+1.1, name, 3.45)
        sheet.text(285, at+1.1, f"{weight:.2f}", 3.45, mono=True, anchor="end")
    sheet.text(213, 68, "Leave 1.8 mm clear at the outline.", 3.45)
    sheet.text(213, 75, "Extend 1.6 mm past the dimension line.", 3.45)
    sheet.caption(213, 94, "Print check")
    sheet.text(213, 104, "Print landscape at actual size.", 3.6, bold=True)
    sheet.text(213, 112, "Measure the bar between the end ticks.", 3.4)
    sheet.line(224, 127, 274, 127, DETAIL)
    for i in range(51):
        tick = 4 if i % 10 == 0 else 2.5 if i % 5 == 0 else 1.5
        sheet.line(224+i, 127, 224+i, 127-tick, GUIDE)
        if i % 10 == 0:
            sheet.text(224+i, 133, i, 3.2, mono=True, anchor="middle")
    sheet.text(249, 143, "50 mm ON PAPER", 3.6, mono=True, bold=True, anchor="middle")
    sheet.text(213, 155, "The part scales to the available area.", 3.4)
    sheet.text(213, 162, "Text, arrows and gaps keep their size.", 3.4)
    return sheet.finish(
        brand="Project Base", title="A4 drawing guide",
        subtitle=f"Rectangular plate     {width:g} × {height:g} mm", scale=ratio(scale),
        code=digest_for(part_id)[:6], phrase=printed_codes(dict(id=part_id))[1].replace("_", " "),
        notes=[
            "Keep the standalone view as a separate file.",
            "Allow room for dimensions before fitting the geometry.",
            "Use one scale for both axes. Mark unscaled views NTS.",
            "AI-generated example. Read the stated dimensions.",
        ],
    )
