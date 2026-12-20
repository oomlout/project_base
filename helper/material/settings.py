"""Shared sRGB to linear conversion for glTF and Cycles."""


def swatch(**kwargs):
    rgb = kwargs["rgb"]
    metallic = kwargs["metallic"]
    roughness = kwargs["roughness"]
    if len(rgb) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in rgb):
        raise ValueError("rgb requires three sRGB bytes")
    linear = []
    for channel in rgb:
        v = channel / 255
        linear.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return {
        "rgb": rgb,
        "linear": linear,
        "metallic": metallic,
        "roughness": roughness,
    }


def preview(result):
    colour = "#%02x%02x%02x" % tuple(result["rgb"])
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="138">'
        f'<rect width="320" height="100" fill="{colour}"/>'
        '<rect y="100" width="320" height="38" fill="#fff"/>'
        f'<text x="12" y="124" font-family="sans-serif" font-size="14">{colour}   '
        f'Metal {result["metallic"]}   Roughness {result["roughness"]}</text></svg>'
    )
