def action(width, height, thickness):
    vertices = [
        [x, y, z]
        for z in (0, thickness)
        for x, y in ((0, 0), (width, 0), (width, height), (0, height))
    ]
    faces = [
        [3, 2, 1, 0],
        [4, 5, 6, 7],
        [0, 1, 5, 4],
        [1, 2, 6, 5],
        [2, 3, 7, 6],
        [3, 0, 4, 7],
    ]
    return {"vertices": vertices, "faces": faces}


def preview(result):
    points = [(x - y, 0.45 * (x + y) - z) for x, y, z in result["vertices"]]
    x, y = map(min, zip(*points))
    w, h = max(p[0] for p in points) - x, max(p[1] for p in points) - y
    margin = max(w, h) * 0.12
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-margin} {y-margin} {w+2*margin} {h+2*margin}">'
    for face, colour in zip((3, 4, 1), ("#5743b2", "#9681ef", "#e5d4ff")):
        poly = " ".join("%g,%g" % points[i] for i in result["faces"][face])
        svg += f'<polygon points="{poly}" fill="{colour}"/>'
    return svg + "</svg>"
