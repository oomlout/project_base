"""UNI-ROYAL 0603, V.3, pages 3 and 4. These dimensions are supplier-specific."""

from helper.dimension.a4 import Sheet, DETAIL, fit_scale, ratio
from helper.label.drawer.working import identity

PART = "electronic_resistor_0603_1000_ohm"


def draw(projection):
    code, phrase = identity(PART, 3)
    length, width, height, electrode = 1.60, 0.80, 0.45, 0.30
    scale = fit_scale(length, width, 164, 81)
    if (length, width, scale) != (1.6, 0.8, 100):
        raise ValueError("Recheck the side view and dimension lanes")
    marking = "01B"
    s = Sheet()
    s.rule(211, 6, 211, 170)
    s.rule(211, 90, 291, 90)
    s.caption(216, 14, "Package")
    s.text(286, 14, "NTS", 3.3, mono=True, anchor="end")
    s.path(projection, 0.32)
    s.caption(11, 14, "Top")
    x, y = 26, 21
    w, h, t, end = (v*scale for v in (length, width, height, electrode))
    s.rect(x, y, w, h, r=2)
    for at in (x+end, x+w-end):
        s.line(at, y, at, y+h, DETAIL)
    s.horizontal(x, x+w, y, 14.5, "1.60 ±0.10")
    s.vertical(y, y+h, x+w, 199, "0.80 ±0.10")
    s.text(x+w/2, y+h/2+11, marking, 34, mono=True, bold=True, anchor="middle")
    s.horizontal(x, x+end, y+h, 111, "0.30 ±0.20")
    s.text(106, 110.4, "Marking position indicative", 3.3, anchor="middle")
    s.caption(11, 123, "Side")
    y = 118
    s.rect(x, y, w, t, r=2)
    for x1, x2 in ((x+end, x+4), (x+w-end, x+w-4)):
        s.path(f"M{x1} {y}v4H{x2}V{y+t-4}H{x1}v4", DETAIL)
    s.line(x+end, y+4, x+w-end, y+4, DETAIL)
    s.vertical(y, y+t, x+w, 199, "0.45 ±0.10")
    s.caption(216, 98, "Electrical data")
    rows = (("Resistance", "1 kΩ"), ("Tolerance", "±1%"), ("Power at 70 °C", "0.10 W"),
            ("Marking", marking), ("E96 value", "100 × 10 Ω"))
    for i, (name, value) in enumerate(rows):
        s.text(216, 108+i*8, name, 3.65)
        s.text(286, 108+i*8, value, 3.9, anchor="end", mono=True, bold=True)
    s.rule(211, 147, 291, 147)
    s.caption(216, 155, "Supplier part")
    s.text(216, 164, "0603WAF1001T5E", 4, mono=True)
    return s.finish(
        brand="OOMP Electronics", title="Thick film chip resistor",
        subtitle="0603  ·  1 kΩ ±1%  ·  UNI-ROYAL  ·  LCSC C21190",
        scale=ratio(scale), code=code, phrase=phrase,
        notes=[
            "UNI-ROYAL, Thick Film Chip Resistors V.3, pp. 3-4.",
            "Both end bands have the same nominal width.",
            "Dimensions apply to the listed supplier part only.",
            "AI-generated reference. Use stated dimensions.",
        ],
    )
