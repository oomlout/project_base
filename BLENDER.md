# Blender views and materials

The helper gallery contains [studio](helper/blender/studio/README.md), [top](helper/blender/top/README.md), [printed](helper/blender/printed/README.md) and [exploded](helper/blender/exploded/README.md) camera examples. View the [palette](helper/material/palette.yaml) and the [complete example](helper/blender/example.yaml) beside their implementations.

| Studio | Top | Exploded | Printed piece |
| --- | --- | --- | --- |
| ![Assembled](helper/blender/studio/examples/01_typical/preview.png) | ![Top](helper/blender/top/examples/01_typical/preview.png) | ![Exploded](helper/blender/exploded/examples/01_typical/preview.png) | ![Printed](helper/blender/printed/examples/01_typical/preview.png) |

## First run in a new checkout

Use Python 3.11+ with PyYAML. Install Blender with Cycles, the STL importer and glTF support. Tested with Blender 5.2.2 on Windows. Set `BLENDER_EXE` to the full executable path if Blender is outside PATH. The Blender subprocess uses only its bundled modules. CPU rendering is available without an OptiX device.

```powershell
python -m helper.blender.example
```

The example creates a 40 × 20 × 6 mm plate in `build/blender/example`, uses it twice, and writes four PNGs and an editable scene to `build/blender/example/three_d_model/`. Check that the teal and yellow plates touch in the studio, separate in the exploded view, and show only yellow from above. The single teal piece has a transparent background. No catalogue, OOMP checkout or external model is needed. To deliberately refresh gallery images, add `--update-previews`, inspect the results, then run the verification commands below.

## Set up a part

Edit `config/part_details/<id>/working.yaml` and merge the following keys into existing mappings. Generate the mesh through the project's normal populate, working_oomp and CAD stages first. The path is relative to the **built part folder**. It must point to a local GLB or STL. Choose the actual export name from your CAD recipe.

```yaml
helpers:
  blender: blender/studio
blender:
  source: three_d_model/working.glb
  width: 1080
  height: 720
  samples: 20
  save_scene: true
  bevel_mm: 0.45
```

In the base template, Make All processes records with a top-level `blender` mapping. `run_blender: false` disables that part. An empty mapping uses the GLB path above. The tools project retains the explicit `python action_make_all.py --render-blender` switch and legacy coloured-model fallback. In either project, use `python working_blender.py --filter <id>` to render an existing export. Pass the actual ID in place of the placeholder. The standalone command reads the built YAML. Rebuild after editing the source definition.

GLBs carry metres and embedded finishes. Preserve them by omitting a material override. STLs use millimetres and default to OOBB teal. Add `material: material/steel` under `helpers` for a uniform finish. Four editable material recipes cover [steel](helper/material/steel/README.md), [rubber](helper/material/rubber/README.md), [plastic](helper/material/plastic/README.md) and [printed PLA](helper/material/printed_pla/README.md). Use sRGB byte triples. The helpers convert to linear channels exactly once. Metallic and roughness are fractions from 0 to 1.

The default views are the chosen primary style and the top view. For a custom set, supply `views` under `blender`. Explicit views replace the defaults. Output names must be `render` or `render_` followed by lowercase letters, digits or underscores. Files go into `three_d_model/`. The scene opens on `render` or the first configured view. Set `save_scene: false` for PNGs only. Previously published files remain if a view is later disabled.

## Assemblies

Replace `source` with an `objects` list. Use one entry per physical instance, including repeats. Coordinates are Z-up in millimetres. Euler angles in `rotation_deg` are XYZ degrees. The worker rotates each instance around its source origin before translating it. For the exploded view, supply distinct world-space offsets. The example below separates the second object by 24 mm. A fused mesh cannot establish the assembly order.

```yaml
blender:
  objects:
    - source: 3dpr_frame.stl
      material: teal
    - source: 3dpr_cover.stl
      material:
        helper: material/plastic
        rgb: [254, 198, 1]
        roughness: 0.4
      position_mm: [0, 0, 6]
      rotation_deg: [0, 0, 0]
      explode_mm: [0, 0, 16]
  views:
    render:
      helper: blender/studio
      margin: 1.2
      eye: [1, -2, 1]
    render_top: blender/top
    render_exploded:
      helper: blender/exploded
      spread: 1.5
```

For individual printed pieces keep the existing `oobb_details.printed_pieces` list. Its publisher still exports `part_<index>/3dpr.png` and honours slot, color and eye. A piece can select `blender: {helper: blender/printed, margin: 1.3}`. A separate piece-level eye takes precedence. The printed image cache includes the source digest, worker code, resolved style and material. The studio batch stages files before publication and checks all requested outputs. If rendering fails, see `build/blender/render.log`.

## What the tools port taught us

- Keep the code root separate from the output root. A test or another project can build into a temporary tree. Load the worker and recipes from the installed checkout.
- Scale light distances and sizes with the mesh span, and power with its square. A fixed rig washed out the long M21 spanner. Fit projected bounds to the actual aspect ratio and use an explicit vertical camera to avoid a rotated plan view.
- A reused STL may need a different colour on each instance. The example catches shared-material leakage. Keep imported GLB materials for multi-colour tools, and keep tool yellow independent from printed PLA yellow.
- Keep executable discovery, registry lookup and YAML validation in regular Python. Exchange resolved JSON with Blender, so its Python installation needs no project dependencies. Do not import bpy when building documentation.

## Porting and verification

A fresh copy of the template includes everything. For an existing project compare and copy `helper/blender/`, `helper/material/`, `components/render_printed_pieces.py`, `tests/test_blender.py` and this guide together. Keep the normal helper framework, `oomp_labels.py` and the printed publisher. Merge the printed publisher's render_jobs and per-piece settings. Adapt `working_blender.py` to pass (folder, part) pairs into `helper.blender.pipeline.publish` and call it after the relevant meshes exist. Preserve local catalogue filters and build flags. The general framework sync excludes these implementations.

```powershell
python action_helper.py examples --changed
python action_helper.py test --changed
python action_helper.py docs
python action_helper.py docs --check
$env:OOMP_BLENDER_TEST = "1"
python -m pytest -q tests/test_blender.py tests/test_printed_pieces.py
```

The gallery tests validate recipe data without rendering. The optional executable test checks PNG dimensions, distinct views, scene creation, transparent output and cache reuse. Inspect a representative real model before publishing a new style.
