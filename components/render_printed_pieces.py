"""Blender worker for resolved STL and glTF jobs. Uses Blender's bundled Python."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def surface(settings):
    material = bpy.data.materials.new("Presentation")
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*settings["linear"], 1)
    shader.inputs["Metallic"].default_value = settings["metallic"]
    shader.inputs["Roughness"].default_value = settings["roughness"]
    return material


def load_meshes(spec, bevel):
    path = spec["path"]
    before = set(bpy.data.objects)
    is_stl = path.lower().endswith(".stl")
    if is_stl:
        bpy.ops.wm.stl_import(filepath=path)
    else:
        bpy.ops.import_scene.gltf(filepath=path, import_pack_images=True)
    bpy.context.view_layer.update()
    added = set(bpy.data.objects) - before
    parts = [(obj, obj.matrix_world.copy()) for obj in added if obj.type == "MESH"]
    if not parts:
        raise ValueError(f"No meshes in {path}")
    for obj, original in parts:
        obj.parent = None
        rotation = Euler([math.radians(v) for v in spec["rotation_deg"]]).to_matrix().to_4x4()
        units = Matrix.Scale(0.001 if is_stl else 1, 4)
        obj.matrix_world = Matrix.Translation(Vector(spec["position_mm"]) * 0.001) @ rotation @ units @ original
        if spec["surface"]:
            obj.data.materials.clear()
            obj.data.materials.append(surface(spec["surface"]))
        if "grip" in obj.name.lower():
            for polygon in obj.data.polygons:
                polygon.use_smooth = True
        elif bevel:
            modifier = obj.modifiers.new(name="Edge highlight", type="BEVEL")
            modifier.width = bevel / (1000 * max(abs(v) for v in obj.scale))
            modifier.segments = 3
            modifier.limit_method = "ANGLE"
            obj.modifiers.new(name="Face normals", type="WEIGHTED_NORMAL")
    for obj in added:
        if obj.type != "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    return [(obj, obj.location.copy(), Vector(spec["explode_mm"]) * 0.001) for obj, _ in parts]


def setup_scene(job):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = job["samples"]
    scene.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "OPTIX"
        if any(d.use for d in prefs.devices):
            scene.cycles.device = "GPU"
    except (ValueError, RuntimeError):
        pass
    scene.render.resolution_x = job["width"]
    scene.render.resolution_y = job["height"]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    return scene


def frame(scene, objects, view):
    for obj, position, offset in objects:
        obj.location = position + offset * view["spread"]
    bpy.context.view_layer.update()
    axis = Vector(view["eye"]).normalized()
    rotation = (-axis).to_track_quat("-Z", "Y")
    # Constrain the top view to X right and Y up even at the tracking pole.
    if axis.x == axis.y == 0 and axis.z > 0:
        rotation = Euler((0, 0, 0)).to_quaternion()
    points = [obj.matrix_world @ Vector(c) for obj, _, _ in objects for c in obj.bound_box]
    projected = [rotation.inverted() @ p for p in points]
    low = Vector([min(p[i] for p in projected) for i in range(3)])
    high = Vector([max(p[i] for p in projected) for i in range(3)])
    centre = rotation @ ((low + high) / 2)
    extent = high - low
    aspect = scene.render.resolution_x / scene.render.resolution_y
    span = max(extent.x, extent.y, extent.z, 0.001)
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.clip_start = 0.00001
    camera.data.clip_end = max(100, span * 10)
    camera.data.ortho_scale = max(extent.x, extent.y * aspect) * view["margin"] / min(1, aspect)
    camera.location = centre + axis * span * 6
    camera.rotation_euler = rotation.to_euler()
    scene.view_settings.view_transform = view["transform"]
    scene.view_settings.exposure = view["exposure"]
    scene.render.film_transparent = view["transparent"]
    scene.render.image_settings.color_mode = "RGBA" if view["transparent"] else "RGB"
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.79, 0.85, 0.94, 1)
    background.inputs["Strength"].default_value = view["ambient"]
    if not view["transparent"]:
        bottom = min(p.z for p in points)
        bpy.ops.mesh.primitive_plane_add(size=span * 40, location=(centre.x, centre.y, bottom - span * 0.001))
        floor = bpy.context.object
        floor.name = "Studio floor"
        paper = bpy.data.materials.new("Warm paper")
        paper.diffuse_color = (0.57, 0.56, 0.53, 1)
        floor.data.materials.append(paper)
    for offset, energy, size in view["lights"]:
        bpy.ops.object.light_add(type="AREA", location=centre + Vector(offset) * span)
        lamp = bpy.context.object
        lamp.data.shape = "DISK"
        lamp.data.energy = energy * (span / 0.1) ** 2
        lamp.data.size = size * span
        lamp.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()


def run(job):
    scene = setup_scene(job)
    directory = Path(job["directory"])
    objects = []
    for spec in job["objects"]:
        objects.extend(load_meshes(spec, job["bevel_mm"]))
    for name, view in job["views"].items():
        before = set(bpy.data.objects)
        frame(scene, objects, view)
        scene.render.filepath = str(directory / (name + ".png"))
        bpy.ops.render.render(write_still=True)
        if job.get("save_scene") and name == ("render" if "render" in job["views"] else next(iter(job["views"]))):
            bpy.context.preferences.filepaths.save_version = 0
            scene.render.filepath = "//" + name + ".png"
            bpy.ops.wm.save_as_mainfile(filepath=str(directory / "working.blend"), compress=True)
        for obj in set(bpy.data.objects) - before:
            bpy.data.objects.remove(obj, do_unlink=True)


if __name__ == "__main__":
    for job in json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8")):
        run(job)
