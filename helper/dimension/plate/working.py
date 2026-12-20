def action(width, height, paper="standalone", part_id="example_plate"):
    if paper == "a4":
        from .sheet import draw
        return draw(width, height, part_id)
    scale = min(210 / width, 112 / height)
    w, h = width * scale, height * scale
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200">
    <g transform="translate({(300-w)/2} {(184-h)/2})" stroke="#413b70" fill="#c4f1f9">
    <rect width="{w}" height="{h}" rx="0"/>
    <path d="M0 {h+10}v10m0 -5h{w}m0 -5v10 M{w+10} 0h10m-5 0v{h}m-5 0h10" fill="none"/>
    <g fill="#2d3748" stroke="none" font-family="sans-serif" text-anchor="middle" font-size="13">
    <text x="{w/2}" y="{h+34}">{width:g} mm</text>
    <text transform="translate({w+33} {h/2}) rotate(-90)">{height:g} mm</text></g></g></svg>"""


def preview(result):
    return result
