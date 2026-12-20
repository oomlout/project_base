# Add or update a part

To add a studio render, follow the [Blender part examples](../../BLENDER.md). Set a top-level `blender` mapping only when the part exports a mesh.

Each part starts in `config/part_details/<oomp-id>/working.yaml`. Use **Add Item** in the web app or create the folder and file yourself. Make All discovers each file on every run.

For example, save this mapping in `config/part_details/oobb_part_plate_3x3/working.yaml`.

```yaml
taxonomy_1: oobb
taxonomy_2: part
taxonomy_3: plate
taxonomy_4: 3x3
oobb_type: plate
width: 3        # OOBB grid units
height: 3       # OOBB grid units
depth: 3        # mm
run_scad: true
run_solidcraft: working_scad
```

Use one mapping per file. Start with `taxonomy_1`, then add up to `taxonomy_15`. Use lowercase letters, digits and single underscores. Quote numeric tokens and YAML keywords such as `"on"`. Join the non-empty tokens in order with underscores to get the folder name. A non-CAD part can omit `oobb_type` and the build switches.

## Keep discoveries with the part

Update the same file as soon as you learn more. Keep every part-specific dimension, tolerance, hole position, rating, material, supplier code, drawing reference and helper choice there. Record units and sources. Distinguish measured values from estimates. Supporting documents can live beside the YAML.

Use the names that the recipe reads. For a CAD part, population copies top-level fields into `oobb_details`. A recipe receives `depth` as `kwargs["depth"]`. A group such as `dimensions_mm: {pitch: 2.54}` stays nested and is available as `kwargs["dimensions_mm"]["pitch"]`. Explicit `oobb_details` fields override matching top-level fields for CAD. Define each value once unless that override is intentional. Helpers can read the original fields with `helper.catalogue.lookup(part_id)`.

## Verify the result

Run `python working_oomp_populate.py` from the project root. Check the values in `parts_source/<oomp-id>/working.yaml`. Run `python action_make_all.py` for the full build. See [CAD building](../../CAD_BUILDING.md#part-definitions) for recipe selection.

Population reads the source files without rewriting them. Changes made only in generated `parts_source/` or `parts/` files can disappear on the next build. Renaming or removing an input leaves any old generated folders on disk.

Older projects can still supply entries in the root `working_manual.yaml`. To migrate one, copy its fields to the new definition with the same taxonomy, then remove that entry from the old list. A duplicate ID in both locations stops population before output is written.
