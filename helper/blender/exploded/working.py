"""Exploded assembly in Z-up world coordinates."""
from helper.blender.settings import camera


def action(**kwargs):
    eye = kwargs.get("eye", [1.15, -1.55, 1.85])
    margin = kwargs.get("margin", 1.18)
    transparent = kwargs.get("transparent", False)
    exposure = kwargs.get("exposure", -0.85)
    spread = kwargs.get("spread", 1)
    # Softbox offsets are multiples of model size. Power is in watts at 100 mm.
    lights = [
        ([-1.3, -1.4, 2.6], 2.6, 2),
        ([0.5, 1.7, 1.2], 1, 1),
        ([2, -0.3, 1.2], 0.5, 1.2),
    ]
    return camera(
        eye=eye,
        margin=margin,
        transparent=transparent,
        exposure=exposure,
        spread=spread,
        lights=lights,
        ambient=0.32,
        transform="Khronos PBR Neutral",
    )
