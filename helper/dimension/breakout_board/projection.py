"""Oblique view of a rounded PCB with visible hole walls. No CAD dependency."""

from math import cos, sin, radians, sqrt


def angled(s, b, cx, cy, area_width, area_height):
    # Rotate the top plane, then foreshorten it. Project thickness along page Y.
    a, t = radians(29), 0.59
    c, q = cos(a), sin(a)
    w, h, r = b.width, b.height, b.corner_radius
    depth = b.thickness*sqrt(1-t*t)
    k = min(area_width/(c*w+q*h), area_height/(t*(q*w+c*h)+depth))
    left = cx - (c*w-q*h)*k/2
    top = cy - (t*(q*w+c*h)+depth)*k/2
    shift = depth/t
    stroke = 0.42/k
    # Vertical projected edges start at the left and right tangent points.
    p = (r*(1-c), h-r+r*q)
    z = (w-r+r*c, r*(1-q))
    s.elements.append(f'<g id="board-profile" transform="matrix({k*c} {k*t*q} {-k*q} {k*t*c} {left} {top})">')
    s.rect(q*shift, c*shift, w, h, stroke, fill="#ececec", r=r)
    s.path(f"M{p[0]} {p[1]}L{z[0]} {z[1]}l{q*shift} {c*shift}"
           f"L{p[0]+q*shift} {p[1]+c*shift}Z", 0, fill="#ececec")
    for x, y in (p, z):
        s.line(x, y, x+q*shift, y+c*shift, stroke)
    s.rect(0, 0, w, h, stroke, fill="white", r=r)
    radius = b.hole_diameter/2
    for i, (x, y) in enumerate(b.holes):
        clip = f"bore-{i}"
        s.elements.append(f'<clipPath id="{clip}"><circle cx="{x}" cy="{y}" r="{radius}"/></clipPath>')
        s.circle(x, y, radius, 0, fill="#dadada")
        s.elements.append(f'<g clip-path="url(#{clip})">')
        s.circle(x+q*shift, y+c*shift, radius, stroke*0.65, fill="white")
        s.elements.append("</g>")
        s.circle(x, y, radius, stroke)
    s.elements.append("</g>")
