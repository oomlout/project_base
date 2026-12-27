# OOMP projects · AI guide

<!-- workshop:start -->
Edit the matching full-ID record under `config/part_details/`. Keep evidence, units and assumptions with the source values.

[Documentation settings](working_ai.yaml) · [Templates](showcase/templates/) · [Design records](config/part_details/)

Run `python action_generate_readmes.py` after populating the first design. Check the generated pages with `python working_showcase.py --check`.
<!-- workshop:end -->

[Overview](README.md) · [Part definitions](config/part_details/README.md) · [CAD options](CAD_BUILDING.md) · [Helper gallery](helper/README.md)

This project is largely AI-generated and intended for reuse by AI assistants and their users. Check each design against its actual application and record what remains uncertain.

## Start a project

Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`. Set the title, purpose, links and featured full ID in [working_ai.yaml](working_ai.yaml). Leave the ID null to select the first materialised design. Enter per-design notes under `overrides`. Edit the [Jinja templates](showcase/templates/) for layout.

Add a project photo with `alt`, `image` and `original` fields. For an OOBB build add a Blender scene with `alt`, `image`, `file` and `caption` fields and set the render argument list in [the build settings](showcase/brief.json). See the [OOBB examples](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/workshop). Make-all runs the configured renderer before updating the workshop sections. The documentation-only command uses existing files.

 Keep the AI disclosure near the title. Record setup requirements, design assumptions, provenance, build commands and validation limits here.

## Native exports and profile choices

The workshop YAML includes optional links to print meshes, nominal STEP files, laser outlines, hole coordinates and measurements. A verified `recommended.3mf` appears before `working.3mf` when both exist. Change the path to match the project's actual profile. Check that each featured and part link points to the file the builder should use. Put profile-specific instructions under the corresponding full ID in `overrides`.

The generated AI notes include a Python example that reads the final mesh reports and checks the printer project and source mesh hashes in `plates.yaml`. Run it from the project root. It uses the OOBB manifest format with repository-relative mesh paths. For a different layout or CAD backend, adapt `ai.source` or the ID's `source` override. Recheck the sliced layers and mechanical fit separately.

## Work on a part

1. Read [AGENTS.md](AGENTS.md) and the matching `config/part_details/<id>/working.yaml`. Taxonomy tokens determine the stable folder name. Keep values, units, uncertainty, evidence and helper choices in that record.
2. Run `python working_oomp_populate.py` from the repository root. Compare the generated `parts_source/<id>/working.yaml` with the source and check any `oobb_details` overrides.
3. Run `python action_make_all.py` with the required OOMP and CAD dependencies installed. Confirm that the selected geometry, drawings and exports exist in `parts/<id>/`. Record the checks actually performed.
4. For a documentation-only refresh run `python action_generate_readmes.py`. It reads existing outputs. New part pages are written for populated definitions or normalized packages. A generated block is delimited by `<!-- oomp:readme:start -->` and `<!-- oomp:readme:end -->`. Keep manual notes outside the block.

## Documentation contract

| File | Reader and content |
| --- | --- |
| `README.md` | A person choosing a part. Show the purpose, main view, practical limits and links to finished resources. |
| `README_AI.md` | An assistant resuming work. Link the source record, explain the build, record evidence and identify open checks. |

Use a relative link to each canonical asset. If a part has `oomp_normalized/`, link to its presentation images and printable files directly. Check the manifest for provenance before using files under `original/`, `original_converted/` or `oomp/`. For other parts, use the available CAD outputs in the part directory. A render alone cannot establish a successful physical build.
