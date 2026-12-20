"""Print-only engineering sheets. Coordinates, line weights and offsets are paper mm."""

from html import escape
from math import hypot, isfinite, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET
import re

BLACK = "#000"
INK = "#000"
FRAME = 3 * 25.4 / 72
RULE = 1.1 * 25.4 / 72
OUTLINE, DETAIL, GUIDE, AXIS = 0.60, 0.35, 0.23, 0.18
GAP, OVERRUN = 1.8, 1.6
MONO = "Consolas, Courier New, monospace"
SANS = "Segoe UI, Helvetica, Arial, sans-serif"


def fit_scale(width, height, available_w, available_h):
    """Fit true geometry into space left AFTER reserving annotation lanes."""
    if not all(isfinite(v) and v > 0 for v in (width, height, available_w, available_h)):
        raise ValueError("Positive finite dimensions required")
    limit = min(available_w / width, available_h / height)
    scales = (1, 2, 2.5, 4, 5, 10, 20, 25, 40, 50, 80, 100, 200, 500, 1000)
    steps = sorted(set(scales) | {1 / n for n in scales}, reverse=True)
    for scale in steps:
        if scale <= limit:
            return scale
    raise ValueError("Use a separate detail drawing")


def ratio(scale):
    return f"{scale:g}:1" if scale >= 1 else f"1:{1/scale:g}"


def tangent_inset(radius):
    """Move the extension start far enough along a tangent to clear the curve."""
    return sqrt(GAP * (2 * radius + GAP)) - GAP


class Sheet:
    def __init__(self):
        self.elements = []

    def text(self, x, y, value, size=3.5, *, anchor="start", bold=False,
             mono=False, angle=0, colour=BLACK):
        self.elements.append(
            f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" fill="{colour}" '
            f'font-family="{MONO if mono else SANS}" font-size="{size:g}" '
            f'font-weight="{700 if mono and bold else 600 if bold else 400}" '
            f'transform="rotate({angle:g} {x:g} {y:g})">{escape(str(value))}</text>'
        )

    def caption(self, x, y, title):
        self.text(x, y, title.upper(), 3.45, bold=True, mono=True)

    def symbol(self, x, y):
        # The first three closed subpaths are the two holes and the perimeter.
        source = Path(__file__).with_name("oomlout-LOGO-unshaded-vector.svg")
        artwork = ET.parse(source).find(".//{*}path").attrib["d"]
        mark = "z".join(artwork.split("z", 3)[:3]) + "z"
        self.elements.append(
            f'<path transform="translate({x:g} {y:g}) scale(0.9)" fill="#000" '
            f'fill-rule="evenodd" d="{mark}"/>'
        )

    def path(self, d, weight=DETAIL, colour=BLACK, fill="none", dash=None, role="detail"):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        self.elements.append(
            f'<path class="{role}" d="{d}" fill="{fill}" stroke="{colour}" '
            f'stroke-width="{weight:g}"{pattern}/>'
        )

    def line(self, x, y, x2, y2, weight=DETAIL, colour=BLACK, **kw):
        self.path(f"M{x:g} {y:g}L{x2:g} {y2:g}", weight, colour, **kw)

    def rule(self, x, y, x2, y2):
        self.line(x, y, x2, y2, RULE, "#000", role="frame")

    def rect(self, x, y, w, h, weight=OUTLINE, fill="none", r=0):
        self.elements.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" '
            f'stroke="{BLACK}" stroke-width="{weight:g}" fill="{fill}"/>'
        )

    def circle(self, x, y, r, weight=OUTLINE, fill="none"):
        self.elements.append(
            f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" stroke="{BLACK}" '
            f'stroke-width="{weight:g}" fill="{fill}"/>'
        )

    def axis(self, x, y, x2, y2):
        self.line(x, y, x2, y2, AXIS, INK, dash="7 1.3 1.3 1.3", role="axis")

    def cross(self, x, y, radius):
        self.axis(x-radius, y, x+radius, y)
        self.axis(x, y-radius, x, y+radius)

    def arrow(self, x, y, dx, dy):
        f = 2.65 / hypot(dx, dy)
        a, b = f * dx, f * dy
        self.path(f"M{x:g} {y:g}l{-a+b*.16:g} {-b-a*.16:g}l{-b*.32:g} {a*.32:g}Z",
                  0.08, INK, INK, role="arrow")

    def leader(self, x, y, elbow_x, elbow_y, end_x):
        self.path(f"M{x:g} {y:g}L{elbow_x:g} {elbow_y:g}H{end_x:g}",
                  GUIDE, INK, role="leader")
        self.arrow(x, y, x-elbow_x, y-elbow_y)

    def _dimension(self, a, b, edge, offset, label, vertical, other):
        """Use identical offsets in each orientation, independent of geometry scale."""
        if b <= a:
            raise ValueError("Dimension endpoints must be ordered")
        def xy(u, v):
            return (v, u) if vertical else (u, v)

        for at, start in ((a, edge), (b, edge if other is None else other)):
            if abs(offset-start) < GAP + 1:
                raise ValueError("Move the dimension farther from the part")
            sign = 1 if offset > start else -1
            self.line(*xy(at, start+sign*GAP), *xy(at, offset+sign*OVERRUN),
                      GUIDE, INK, role="extension")
        short = b-a < 9
        pad = 4 if short else 0
        self.line(*xy(a-pad, offset), *xy(b+pad, offset), GUIDE, INK, role="dimension")
        self.arrow(*xy(a, offset), *xy(1 if short else -1, 0))
        self.arrow(*xy(b, offset), *xy(-1 if short else 1, 0))
        self.text(*xy((a+b)/2, offset-1.55), label, 3.85, mono=True,
                  anchor="middle", angle=-90 if vertical else 0, colour=INK)

    def horizontal(self, left, right, edge, y, label, other=None):
        self._dimension(left, right, edge, y, label, False, other)

    def vertical(self, top, bottom, edge, x, label, other=None):
        self._dimension(top, bottom, edge, x, label, True, other)

    def finish(self, *, brand, title, subtitle, scale, code, phrase, notes):
        """Draw the information block below the usable rectangle (6,6) to (291,170)."""
        if not re.fullmatch("[0-9a-fA-F]{6}", code) or len(phrase.split()) not in (3, 4):
            raise ValueError("Include a six-digit MD5 prefix and the part's BIP39 phrase")
        if len(notes) > 4 or any(len(note) > 66 for note in notes):
            raise ValueError("Put extended notes in the accompanying guide")
        self.rule(6, 170, 291, 170)
        self.rule(117, 170, 117, 204)
        self.rule(228, 170, 228, 204)
        self.rule(117, 190, 291, 190)
        self.rule(193, 190, 193, 204)
        self.rule(258, 170, 258, 204)
        self.caption(10, 176.5, "Drawing notes")
        for i, note in enumerate(notes):
            self.text(10, 182.7+5.4*i, note, 3.05)
        self.text(121, 175.6, brand.upper(), 3.2, mono=True, bold=True)
        self.symbol(208, 175.5)
        self.text(121, 182.4, title, 5.75, bold=True)
        self.text(121, 187.7, subtitle, 3.25)
        for x, y, field, value, size in (
            (121, 195, "BIP39", phrase, 3.55),
            (197, 195, "MD5-6", code.upper(), 4.55),
            (232, 176, "SCALE", scale, 4.35),
            (262, 176, "UNITS", "mm", 4.35),
            (232, 195, "FORMAT", "A4", 3.8),
            (262, 195, "SHEET", "1 OF 1", 3.8),
        ):
            self.text(x, y, field, 2.85, mono=True)
            self.text(x, y+(8 if y==176 else 6), value, size, mono=True, bold=True)
        body = "\n".join(self.elements)
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">
<title>{escape(title)} - {code.upper()} - {escape(phrase)}</title>
<rect width="297" height="210" fill="white"/>
{body}
<rect x="6" y="6" width="285" height="198" rx="3" stroke="black" stroke-width="{FRAME:g}" fill="none"/>
</svg>
"""
