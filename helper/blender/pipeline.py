"""Build validated JSON jobs outside Blender. Only the worker needs bpy."""
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from helper._framework.discovery import ROOT, registry
from helper._framework.validation import local, read
from helper.blender.settings import vector

WORKER = ROOT / "components/render_printed_pieces.py"


@lru_cache(maxsize=1)
def palette():
    return read(ROOT / "helper/material/palette.yaml")


def recipe(category, spec):
    if isinstance(spec, str):
        spec = {
            "helper": spec,
        }
    if not isinstance(spec, dict):
        raise ValueError(f"Expected a {category} helper or a mapping")
    options = spec.copy()
    key = options.pop("helper", None)
    if not isinstance(key, str) or not key.startswith(category + "/"):
        raise ValueError(f"Expected a {category} helper, got {key!r}")
    return registry().require(key).run(**options)


def material(spec):
    if isinstance(spec, str):
        spec = palette().get(spec, spec)
    return recipe("material", spec)


def instance(**kwargs):
    path = Path(kwargs["path"]).resolve()
    finish = kwargs.get("material")
    position = vector(kwargs.get("position_mm", [0, 0, 0]))
    angles = vector(kwargs.get("rotation_deg", [0, 0, 0]))
    offset = vector(kwargs.get("explode_mm", [0, 0, 0]))
    if not path.is_file() or path.suffix.lower() not in (".stl", ".glb"):
        raise ValueError(f"Expected a local STL or GLB file: {path}")
    if finish is None and path.suffix.lower() == ".stl":
        finish = "teal"
    return {
        "path": str(path),
        "surface": material(finish) if finish is not None else None,
        "position_mm": position,
        "rotation_deg": angles,
        "explode_mm": offset,
    }


def job(**kwargs):
    part = kwargs["part"]
    folder = Path(kwargs["folder"]).resolve()
    config = part["blender"]
    if not isinstance(config, dict):
        raise ValueError("blender must be a mapping")
    allowed = {"source", "objects", "views", "width", "height", "samples", "save_scene", "bevel_mm"}
    if config.keys() - allowed:
        raise ValueError(f"Unknown Blender settings {config.keys() - allowed}")
    style, _ = registry().select("blender", part)
    finish, _ = registry().select("material", part)
    views = config.get("views", {
        "render": style.key if style else "blender/studio",
        "render_top": "blender/top",
    })
    if not isinstance(views, dict) or not views:
        raise ValueError("Choose at least one Blender view")
    styles = {}
    for name, settings in views.items():
        if not isinstance(name, str) or not re.fullmatch(r"render(?:_[a-z0-9_]+)?", name):
            raise ValueError(f"Invalid view filename: {name}")
        styles[name] = recipe("blender", settings)
    meshes = config.get("objects")
    if meshes is None:
        meshes = []
        meshes.append({
            "source": config.get("source", "three_d_model/working.glb"),
        })
    elif "source" in config or not isinstance(meshes, list) or not meshes:
        raise ValueError("Use source or a non-empty objects list")
    objects = []
    for mesh in meshes:
        if not isinstance(mesh, dict) or "source" not in mesh or mesh.keys() - {
            "source", "position_mm", "rotation_deg", "explode_mm", "material",
        }:
            raise ValueError(f"Invalid Blender object {mesh}")
        options = mesh.copy()
        source = local(folder, options.pop("source"))
        options.setdefault("material", finish.key if finish else None)
        objects.append(instance(path=source, **options))
    if any(view["spread"] for view in styles.values()) and (
        len(objects) < 2 or len({tuple(o["explode_mm"]) for o in objects}) < 2
    ):
        raise ValueError("An exploded view needs separate objects with distinct explode_mm offsets")
    result = {
        "objects": objects,
        "views": styles,
        "width": config.get("width", 1080),
        "height": config.get("height", 720),
        "samples": config.get("samples", 20),
        "save_scene": config.get("save_scene", True),
        "bevel_mm": config.get("bevel_mm", 0.45),
    }
    for key, minimum, maximum in (("width", 16, 16384), ("height", 16, 16384), ("samples", 1, 4096)):
        if type(result[key]) is not int or not minimum <= result[key] <= maximum:
            raise ValueError(f"Invalid {key}, expected {minimum} to {maximum}")
    if type(result["save_scene"]) is not bool or type(result["bevel_mm"]) not in (int, float) or not 0 <= result["bevel_mm"] <= 10:
        raise ValueError("Expected a boolean save_scene and bevel_mm between 0 and 10")
    return result


def render(jobs, **kwargs):
    root = Path(kwargs.get("root", ROOT))
    executable = kwargs.get("blender") or os.getenv("BLENDER_EXE") or "blender"
    cache = root / "build/blender"
    if not jobs:
        return
    if not shutil.which(executable):
        raise FileNotFoundError("Set BLENDER_EXE or add Blender to PATH")
    cache.mkdir(parents=True, exist_ok=True)
    log_path = cache / "render.log"
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        copies = []
        batch = []
        for number, (destination, settings) in enumerate(jobs):
            stage = Path(tmp).resolve() / str(number)
            stage.mkdir()
            batch.append({
                **settings,
                "directory": str(stage),
            })
            for view in settings["views"]:
                copies.append((stage / (view + ".png"), destination / (view + ".png")))
            if settings.get("save_scene"):
                copies.append((stage / "working.blend", destination / "working.blend"))
        spec = Path(tmp).resolve() / "jobs.json"
        spec.write_text(json.dumps(batch, allow_nan=False), encoding="utf-8")
        with log_path.open("w") as log:
            process = subprocess.run([
                str(executable), "--background", "--factory-startup", "--python-exit-code", "1",
                "--python", str(WORKER), "--", str(spec),
            ], stdout=log, stderr=subprocess.STDOUT)
        if process.returncode or any(not src.is_file() or not src.stat().st_size for src, _ in copies):
            raise RuntimeError(f"Blender failed or missed an output. See {log_path}")
        for src, dest in copies:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)


def publish(records, **kwargs):
    jobs = []
    for folder, part in records:
        if "blender" not in part or not part.get("run_blender", True):
            continue
        try:
            jobs.append((folder / "three_d_model", job(folder=folder, part=part)))
        except ValueError as exc:
            raise ValueError(f"{folder.name}: {exc}") from exc
    render(jobs, **kwargs)
