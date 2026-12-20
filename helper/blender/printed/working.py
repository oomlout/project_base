"""Printed piece in Z-up world coordinates."""
from helper.blender.settings import camera


def action(**kwargs):
    eye = kwargs.get("eye", [1.15, -1.55, 1.85])
    margin = kwargs.get("margin", 1.1)
    transparent = kwargs.get("transparent", True)
    exposure = kwargs.get("exposure", 0)
    spread = 0
    # Softbox offsets are multiples of model size. Power is in watts at 100 mm.
    lights = [
        ([-2, -3, 5], 2, 3),
        ([3, -1, 3], 1, 3),
        ([0, 4, 4], 2, 3),
    ]
    return camera(
        eye=eye,
        margin=margin,
        transparent=transparent,
        exposure=exposure,
        spread=spread,
        lights=lights,
        ambient=0.7,
        transform="AgX",
    )
