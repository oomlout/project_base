# Part definitions

Keep paired `README.md` and `README_AI.md` files in the project root and generated part folders. Put the purpose, main image, AI origin and finished-file links in the short overview. Keep provenance, reproducible commands, assumptions and open checks in the AI guide. Link existing assets in `oomp_normalized/` directly when present. Run `python action_generate_readmes.py` for a documentation-only refresh and keep manual notes outside the generated markers.

Create and maintain one [source definition](config/part_details/README.md) per part in
`config/part_details/<oomp-id>/working.yaml`. Read it before starting work on that part.

- Whenever you discover or correct a part detail, update that YAML in the same task. Record dimensions, units, tolerances, hole centres, clearances, material, identifiers, references and any other inputs needed for later builds. Keep the evidence and any uncertainty with the values. Preserve unrelated fields and existing notes.
- Keep part-specific values in the definition. Pass them into reusable Python recipes, drawings, labels and helpers. Use the field names and units expected by the consumer. Check for existing `oobb_details` overrides before changing a dimension.
- Treat `parts_source/` and `parts/` as generated output. Never leave a discovery only in a generated file, a Python constant, a helper example, a research note or chat. The root `working_manual.yaml` is for older projects.
- Run `python working_oomp_populate.py` from the project root. Confirm that the new values reach `parts_source/<oomp-id>/working.yaml` and, for CAD, its `oobb_details`. Check the affected output when possible.

<!-- workshop:start -->
## OOBB documentation and scenes

Start at [README_AI.md](README_AI.md) and open the matching full ID under `parts/`. Read its inputs before editing. Edit the matching full-ID record under `config/part_details/`. Keep evidence, units and assumptions with the source values. Keep physical piece numbers stable. Use named lists, explicit append calls and editable kwargs defaults. Run populate, working_oomp and the affected working stages through the project build.

Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition.

Use teal as the primary OOBB plate colour, black second and sunflower yellow third. Never use white for OOBB plates. Show OOBB mounting plates and adapters at real hole centres. Use wood screws with matching cosmetic adapters and caps on wall-mounted tool holders. Check bolt heads, nuts and the full path of moving parts for interference.

Keep real workshop photos first. Show the actual assembly in use in Blender and identify illustrative props. Use sourced OOMP hex bolts for M6, countersunk M3 screws in countersinks and M3 socket caps on flat seats. Keep general plates mechanical. Record model origins and check scale, seating and clearance.

Edit [working_ai.yaml](working_ai.yaml) for prose, links and optional full-ID overrides. Keep geometry in the design records. For shared layout changes edit the [OOBB base templates](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/workshop/templates) and sync the local copies. Keep project-specific notes outside generated sections.

Install `showcase/requirements.txt`. Refresh with `python working_showcase.py` or add `--render` after a scene edit. Run `python working_showcase.py --check` and test the changed ID's Python example. Publish individual files.
<!-- workshop:end -->

## Publishing a new OOBB family

Read the populated IDs and inspect the available exports before writing the overview. Show the current variants together in a Blender scene when their assembly or use differs. Check the installed meshes, including moving parts at both limits, and leave room for the fasteners. Keep a real photo first when available.

Set the featured ID and assembly site in `working_ai.yaml`. Verify the hosted HTML opens, then check the offline download separately. Keep design-specific uses, fit checks and exceptions in `overrides`. Document any solid centre, nonstandard bearing seat, special print setting or other choice that changes which file to print.

Put the verified print profile before any comparison project. The starter recognises `recommended.3mf` alongside `working.3mf`. Use the actual profile filename in the YAML and check the first layer preserves functional features. Test the exact ID's reproduction code and the exported file checks. Keep the native print mesh, nominal STEP and laser outline distinct. Publish the individual files and wire the build and documentation into make-all.
