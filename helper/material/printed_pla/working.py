"""Printed PLA presentation material."""
from helper.material.settings import preview as preview, swatch


def action(**kwargs):
    rgb = kwargs.get("rgb", [0, 177, 183])
    metallic = kwargs.get("metallic", 0)
    roughness = kwargs.get("roughness", 0.4)
    return swatch(rgb=rgb, metallic=metallic, roughness=roughness)
