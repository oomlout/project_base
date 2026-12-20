"""DC-022B sheet based on Switch Electronics drawing 210011, page 1."""

from math import sqrt
from helper.dimension.a4 import Sheet, DETAIL, INK, OUTLINE, fit_scale, ratio, tangent_inset
from helper.label.drawer.working import identity

PART = "electronic_connector_dc_power_jack_2_1_mm_x_5_5_mm_panel_mount_solder_lug_switch_electronics_dc_022b"
SHAFT_DIAMETER_MM = 8.0
SHAFT_ACROSS_FLATS_MM = 6.8


def shaft_profile(x, y, pixels_per_mm):
    """Draw the M8 shaft envelope clipped by two parallel flats."""
    radius = SHAFT_DIAMETER_MM * pixels_per_mm / 2
    flat = SHAFT_ACROSS_FLATS_MM * pixels_per_mm / 2
    chord = sqrt(radius**2 - flat**2)
    r = f"{radius:g}"
    return (
        f"M{x-chord:.2f} {y-flat:.2f}H{x+chord:.2f}"
        f"A{r} {r} 0 0 1 {x+chord:.2f} {y+flat:.2f}H{x-chord:.2f}"
        f"A{r} {r} 0 0 1 {x-chord:.2f} {y-flat:.2f}Z"
    )


def draw(projection):
    code, phrase = identity(PART, 3)
    s = Sheet()
    detail = {"panel_thickness_max_mm": 4.0, "housing_material": "PBT"}
    scale = fit_scale(17.8, 10, 94, 53)
    if scale != 5 or (SHAFT_DIAMETER_MM, SHAFT_ACROSS_FLATS_MM) != (8.0, 6.8):
        raise ValueError("Review the dimension chains if the socket envelope changes")
    s.rule(211, 6, 211, 170)
    s.rule(6, 90, 291, 90)
    s.rule(87, 6, 87, 170)
    s.caption(11, 14, "Front")
    s.caption(92, 14, "Side")
    s.caption(216, 14, "Assembly")
    s.text(286, 14, "NTS", 3.3, anchor="end", mono=True)
    s.path(projection, 0.34)
    s.caption(11, 98, "Fixing nut")
    s.caption(92, 98, "Panel openings")
    s.caption(216, 98, "Connections")

    # Concentric bezel, plug opening and centre contact.
    for r, weight in ((25, OUTLINE), (22.25, DETAIL), (15.75, DETAIL),
                      (14, OUTLINE), (5.25, DETAIL), (4.5, DETAIL)):
        s.circle(49, 48, r, weight)
    s.rect(36, 46.3, 3.5, 3.4, DETAIL)
    s.cross(49, 48, 29)
    s.vertical(23, 73, 49-tangent_inset(25), 15, "Ø10.0")
    s.leader(58.9, 38.1, 73, 19.5, 82)
    s.text(82, 17.8, "Ø5.6", 3.85, mono=True, anchor="end", colour=INK)
    s.text(49, 84, "2.1 × 5.5 mm mating plug", 3.4, anchor="middle")

    # The flange starts at x=101. Thread is conventional, with the nut removed.
    s.path("M103.75 25.75H102L101 26.75V69.25L102 70.25H103.75Z", DETAIL)
    s.rect(103.75, 23, 17.25, 50)
    for sign in (-1, 1):
        outer = 48+sign*20
        root = 48+sign*18
        d = f"M121 {outer}"
        for i in range(5):
            d += f"l2.5 {-sign*2}l2.5 {sign*2}"
        s.path(d + f"H161V{root}", OUTLINE)
        s.line(121, root, 146, root, 0.25)
        s.line(146, outer, 146, 48+sign*8, DETAIL)
    s.line(161, 30, 161, 66, OUTLINE)
    s.rect(161, 32.75, 22.5, 4, DETAIL)
    s.rect(161, 59.25, 29, 4, DETAIL)
    s.axis(96, 48, 196, 48)
    s.horizontal(101, 121, 25.75, 18, "4.0", other=23)
    s.horizontal(121, 161, 23, 18, "8.0", other=28)
    s.horizontal(161, 183.5, 28, 18, "4.5 ±0.3", other=32.75)
    s.horizontal(161, 190, 68, 74.7, "5.8 ±0.3", other=63.25)
    s.horizontal(101, 190, 70.25, 84, "(17.8)", other=74.5)
    s.leader(128.5, 30, 131, 40, 144)
    s.text(144, 38.4, "M8 × 1", 3.5, mono=True, anchor="end", colour=INK)
    for number, at, tip in ((4, 34.75, 183.5), (5, 61.25, 190)):
        s.line(tip+1.8, at, 196.4, at, 0.23, INK)
        s.circle(200, at, 3.6, DETAIL)
        s.text(200, at+1.35, number, 4, mono=True, anchor="middle")

    # Hexagon across flats and nominal pitch diameter representation.
    cx, cy, apothem = 49, 130, 27.5
    half_side = apothem / sqrt(3)
    coords = [(cx+half_side*u, cy+apothem*v)
              for u, v in [(-2, 0), (-1, -1), (1, -1), (2, 0), (1, 1), (-1, 1)]]
    s.path("M" + "L".join(f"{x:g} {y:g}" for x, y in coords) + "Z", OUTLINE)
    s.circle(cx, cy, 26.5, DETAIL)
    s.circle(cx, cy, 18, OUTLINE)
    s.path("M69 130A20 20 0 1 1 49 110", 0.25)
    s.cross(cx, cy, 23)
    s.vertical(102.5, 157.5, cx-half_side, 12, "11")
    s.text(49, 165, "M8 × 1  ·  Thickness 2.0", 3.35, anchor="middle")

    s.text(118, 104.5, "Round", 3.55, bold=True, anchor="middle")
    s.text(173, 104.5, "Double-D", 3.55, bold=True, anchor="middle")
    s.circle(118, 129, scale*SHAFT_DIAMETER_MM/2)
    s.path(shaft_profile(173, 129, scale), OUTLINE)
    for x in (118, 173):
        s.cross(x, 129, 22)
        s.horizontal(x-20, x+20, 129+tangent_inset(20), 157, "Ø8.0" if x == 118 else "Ø8.0 arcs")
    chord = scale*sqrt(SHAFT_DIAMETER_MM**2-SHAFT_ACROSS_FLATS_MM**2)/2
    s.vertical(112, 146, 173+chord+1.5, 204, "6.8")
    s.text(149, 165, f"Listing  ·  Ø8 round opening  ·  Panel up to {detail['panel_thickness_max_mm']:g} mm",
           3.45, anchor="middle")

    for n, y in ((4, 109), (5, 123)):
        s.circle(250, y, 1.15, DETAIL)
        s.circle(258, y, 3.5, DETAIL)
        s.text(258, y+1.35, n, 4, anchor="middle", mono=True)
        s.text(265, y+1.2, "Centre" if n==4 else "Sleeve", 3.65)
    s.path("M219 107.8H232V110.2H219A1.2 1.2 0 0 1 219 107.8ZM232 105V113M232 109H248.85"
           "M218 123H221L224 119L227 123H248.85", 0.45)
    s.rule(211, 133, 291, 133)
    s.caption(216, 141, "Rating")
    for i, (name, value) in enumerate((("DC load", "30 V  ·  0.5 A"), ("Termination", "Solder lug"),
                                        ("Housing", detail["housing_material"]))):
        s.text(216, 149+7*i, name, 3.45)
        s.text(286, 149+7*i, value, 3.55, mono=True, anchor="end")

    return s.finish(
        brand="OOMP Electronics", title="Panel mount DC power socket",
        subtitle="DC-022B  ·  Switch Electronics 210011", scale=ratio(scale),
        code=code, phrase=phrase,
        notes=[
            "Switch Electronics drawing 210011, p. 1. Nut shown separately.",
            "Listing gives 18.2 × Ø10.2. Drawing gives 17.8 × Ø10.0.",
            "Double-D follows the shaft. Allow clearance before cutting.",
            "AI-generated reference. Use stated dimensions.",
        ],
    )
