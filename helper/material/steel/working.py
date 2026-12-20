"""Brushed steel presentation material."""
from helper.material.settings import preview as preview, swatch


def action(**kwargs):
    rgb = kwargs.get("rgb", [145, 148, 150])
    metallic = kwargs.get("metallic", 0.68)
    roughness = kwargs.get("roughness", 0.4)
    return swatch(rgb=rgb, metallic=metallic, roughness=roughness)
