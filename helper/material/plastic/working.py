"""Moulded plastic presentation material."""
from helper.material.settings import preview as preview, swatch


def action(**kwargs):
    rgb = kwargs.get("rgb", [249, 191, 12])
    metallic = kwargs.get("metallic", 0)
    roughness = kwargs.get("roughness", 0.33)
    return swatch(rgb=rgb, metallic=metallic, roughness=roughness)
