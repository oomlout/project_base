"""Rubber grip presentation material."""
from helper.material.settings import preview as preview, swatch


def action(**kwargs):
    rgb = kwargs.get("rgb", [42, 42, 45])
    metallic = kwargs.get("metallic", 0)
    roughness = kwargs.get("roughness", 0.61)
    return swatch(rgb=rgb, metallic=metallic, roughness=roughness)
