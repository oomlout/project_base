"""Optional CadQuery adapter. The included examples already have projected edges."""

import xml.etree.ElementTree as ET


def project(shape, direction, cx, cy, w, h):
    from cadquery.occ_impl.exporters import svg

    # Fit the actual visible edges. Ignore the exporter's screen size and margin.
    if min(w, h) <= 0:
        raise ValueError("The projection needs a positive view area")
    raw = svg.getSVG(shape, {"projectionDir": direction, "showHidden": False,
                             "showAxes": False})
    edges = []
    for path in ET.fromstring(raw).iter("{http://www.w3.org/2000/svg}path"):
        points = [tuple(map(float, p[1:].split(","))) for p in path.get("d").split()]
        if len(points) > 1:
            edges.append(points)
    if not edges:
        raise ValueError("This view has no visible edges")
    xs, ys = zip(*(p for edge in edges for p in edge))
    if max(xs) == min(xs) or max(ys) == min(ys):
        raise ValueError("Select a projection with visible width and height")
    scale = min(w / (max(xs)-min(xs)), h / (max(ys)-min(ys)))
    mx, my = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    return "".join(("L" if i else "M") + f"{cx+(x-mx)*scale:.2f} {cy-(y-my)*scale:.2f}"
                   for edge in edges for i, (x, y) in enumerate(edge))
