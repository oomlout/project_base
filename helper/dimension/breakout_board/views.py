"""Paper-space annotation, with the same nominal board in all three views."""

from math import hypot, sqrt
from helper.dimension.a4 import AXIS, DETAIL, OUTLINE, GAP, tangent_inset
from .projection import angled


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


def coordinate(value):
    """Use aligned decimals in the schedule without rounding away a third place."""
    return f"{value:.2f}" if round(value, 2) == value else f"{value:.3f}"


def outline(s, b, x, y, k, weight):
    s.rect(x, y, b.width*k, b.height*k, weight, r=b.corner_radius*k)
    for u, v in b.holes:
        s.circle(x+u*k, y+v*k, b.hole_diameter*k/2, weight)


def plan(s, b, x, y, k):
    w, h = b.width*k, b.height*k
    right, bottom = x+w, y+h
    r = b.hole_diameter*k/2
    xs, ys = zip(*b.holes)
    x1, x2 = x+min(xs)*k, x+max(xs)*k
    y1, y2 = y+min(ys)*k, y+max(ys)*k
    if (min(x1-x, right-x2, y1-y, bottom-y2) < r+2.5 or
            x2-x1 < 2*r+45 or y2-y1 < 2*r+20):
        raise ValueError("Use a separate detail for this closely spaced hole layout")
    if (min(x1-x, y2-y1, y1-y) < 9 or x1+r+21 > x+w/2
            or x2-r-21 < x+w/2 or y1+r+8 > y+h/2 or y2-r-8 < y+h/2):
        raise ValueError("Move the dimension lanes or use a separate enlarged detail")
    outline(s, b, x, y, k, OUTLINE)
    for n, (u, v) in enumerate(b.holes, 1):
        cx, cy = x+u*k, y+v*k
        # Project across the board only where a dimension has no nearer hole.
        down = len(b.holes) == 2 and v == min(ys)
        across = len(b.holes) == 2 and u == min(xs)
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            reach = r+2
            if dx == 1 and across:
                reach = right-cx-GAP
            if dy == 1 and down:
                reach = bottom-cy-GAP
            s.axis(cx, cy, cx+dx*reach, cy+dy*reach)
        if down:
            label_x = cx+(1 if u < b.width/2 else -1)*(r+5)
            label_y = cy+6 if across else cy+1.1
        else:
            label_x = cx
            label_y = cy+r+6 if v < b.height/2 else cy-r-3.5
        s.text(label_x, label_y, f"H{n}", 3.4, mono=True, anchor="middle")

    # Dimension the envelope separately from the centre-to-centre mounting pattern.
    s.horizontal(x, right, y, y-14, number(b.width))
    s.vertical(y, bottom, x, x-14, number(b.height))
    s.horizontal(x, x1, bottom, bottom+14, number(min(xs)))
    s.horizontal(x1, x2, bottom, bottom+14, number(max(xs)-min(xs)))
    s.vertical(y, y1, right, right+14, number(min(ys)))
    s.vertical(y1, y2, right, right+14, number(max(ys)-min(ys)))

    # Mark the theoretical corner even when there is no material at (0,0).
    tangent = b.corner_radius*k
    if tangent >= 6:
        reach = tangent - GAP - tangent_inset(tangent)
        s.elements.append('<g id="coordinate-origin">')
        if reach > 1:
            s.line(x, y+1, x, y+reach, AXIS)
            s.line(x+1, y, x+reach, y, AXIS)
        s.circle(x, y, 1, 0.25)
        s.elements.append("</g>")
    s.text(x-2, y-3.2, "(0,0)", 3.3, mono=True, anchor="end")

    if b.corner_radius:
        inset = b.corner_radius*k*(1-1/sqrt(2))
        s.leader(x+inset, bottom-inset, x-5, bottom+5, x-22)
        s.text(x-22, bottom+3.4, f"4× R{number(b.corner_radius)}", 3.3, mono=True)

    # Lead from the lower hole towards the free space in the board centre.
    u, v = min(b.holes, key=lambda p: (-p[1], p[0]))
    cx, cy = x+u*k, y+v*k
    sign = 1 if u < b.width/2 else -1
    mx, my = x+w/2, y+h/2+1
    elbow = mx-sign*16
    dx, dy = elbow-cx, my-cy
    f = r / hypot(dx, dy)
    s.leader(cx+dx*f, cy+dy*f, elbow, my, mx+sign*16)
    s.text(mx, my-1.8, f"{len(b.holes)} × Ø{number(b.hole_diameter)} THRU", 4.05,
           anchor="middle", mono=True, bold=True)
    s.text(mx, my+5, "mm  ·  +X right  ·  +Y down", 3.1, anchor="middle")


def sheet_views(s, b):
    s.rule(216, 6, 216, 170)
    s.rule(216, 69, 291, 69)
    s.rule(216, 123, 291, 123)
    s.caption(11, 14, "Mounting outline")
    s.caption(221, 14, "Board profile")
    s.text(286, 14, "NTS", 3.35, mono=True, anchor="end")
    angled(s, b, 253.5, 38, 62, 38)
    s.text(253.5, 64, f"PCB thickness  {number(b.thickness)} mm", 3.5, anchor="middle")

    s.caption(221, 77, "Absolute hole coordinates")
    s.text(286, 77, "mm", 3.35, mono=True, anchor="end")
    s.text(221, 83, "(0,0) upper left  ·  +X right  ·  +Y down", 3.05)
    columns = (225, 244, 264, 282)
    for cx, label in zip(columns, ("ID", "X", "Y", "Ø")):
        s.text(cx, 90, label, 3.45, bold=True, mono=True, anchor="middle")
    s.line(220, 92, 287, 92, DETAIL)
    step = 28 / len(b.holes)
    for i, (u, v) in enumerate(b.holes):
        row = (f"H{i+1}", coordinate(u), coordinate(v), coordinate(b.hole_diameter))
        for cx, value in zip(columns, row):
            s.text(cx, 93.5+(i+0.5)*step, value, 3.65, mono=True, anchor="middle")
        if i+1 < len(b.holes):
            s.line(220, 92.3+(i+1)*step, 287, 92.3+(i+1)*step, AXIS)
    s.caption(221, 131, "Actual size")
    s.text(286, 131, "1:1", 3.35, mono=True, anchor="end")
    outline(s, b, 253.5-b.width/2, 150-b.height/2, 1, DETAIL)
