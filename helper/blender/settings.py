"""Validate render settings in regular Python, before launching Blender."""
from math import isfinite


def vector(value):
    if not isinstance(value, list) or len(value) != 3 or not all(
        type(v) in (int, float) and isfinite(v) for v in value
    ):
        raise ValueError(f"Expected three finite coordinates, got {value!r}")
    return value


def camera(**kwargs):
    eye = vector(kwargs["eye"])
    if not any(eye):
        raise ValueError("Camera direction cannot be zero")
    return kwargs
