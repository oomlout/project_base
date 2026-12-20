# Using the folder helpers in a new project

Try the [Blender starter](../BLENDER.md) with `python -m helper.blender.example`. The registered camera and material examples work without Blender. Rendering the full fixture requires Blender on PATH or `BLENDER_EXE`.

The examples depend on Python 3.10+ and PyYAML. They run without a CAD installation, a browser server or access to any sibling repository.

For print work, open the [A4 drawing and label guide](A4_GUIDE.md) and [four-page proof](a4_review.pdf). The [multi-view examples](dimension/a4_examples/documentation.html) and [drawer labels](label/drawer/documentation.html) include their source code and sample inputs.

For PCB outlines, see the [breakout board examples](A4_GUIDE.md#breakout-board-outlines) and [A4 proof](dimension/breakout_board/proofs/breakout_boards.pdf). Use `python action_helper.py explain --part example_breakout_30x20` to check how the starter selects the drawing and label helpers.

```sh
python action_helper.py list
python action_helper.py explain --part example_plate
python action_helper.py example three_d/plate
python action_helper.py test
python action_helper.py docs --open
python action_helper.py docs --check
```

## Add a project-specific implementation

For a drawing helper, follow the [A4 print guide](A4_GUIDE.md). Keep the standalone view and add a separate, scaled sheet. Copy `helper/dimension/a4.py` and `helper/dimension/oomlout-LOGO-unshaded-vector.svg` together when adopting this optional print style. Declare both in the helper dependencies. Framework sync leaves them in project control.

Follow [AGENTS.md](AGENTS.md). Keep one action in each helper folder. A project owns its own `helper/catalogue.py` for record lookup and selection fields. Use `helper/project.yaml` to set the project name and an optional guide filename. A relative `parts` URL is resolved from the per-helper pages. Keep the dependency list in each definition current.

A project entry point can request the appropriate action by category.

```python
from helper._framework.discovery import registry

def plate_view(part):
    helper, reason = registry().select("dimension", part)
    if helper is None:
        raise ValueError(f"No matching dimensions for {part['id']}")
    return helper.run(width=part["width"], height=part["height"])
```

For `{"id": "example_plate", "shape": "plate", "width": 40, "height": 20}` this returns a dimensioned SVG. Selection fields match by equality. All fields must match and each value must be in its allowed list. An optional explicit mapping such as `helpers: {dimension: dimension/plate}` takes precedence. Match names are data. Python imports occur only when the chosen action runs.

## Maintain an independent copy

A new project can copy this base, then replace the starter helpers and example catalogue adapter with its own. Existing projects can compare their shared files from this checkout with `python -m helper._framework.sync PATH_TO_PROJECT`. Exit status 1 lists differences. Review local edits before adding `--apply` to copy the allowlisted files. The list excludes the project configuration, catalogue adapter, implementations, generated pages and build scripts. Each checkout keeps running on its own after the copy.

Use the following call after the existing successful full build.

```python
from helper._framework.discovery import ROOT
from helper._framework.documentation import generate_documentation

generate_documentation(ROOT)
```

The function accepts `helpers=["dimension/plate"]`, `formats=("html", "md", "json")` and `check=True`. It returns paths that changed or would change. Shared indexes are recalculated on a targeted update. The generator reads saved previews and verification receipts without starting geometry engines. The two native CAD entry points keep their existing recipe and export policies.

## Changing the framework

Run `python -m unittest helper._framework.test_registry`, then the example and documentation checks above. Run the repository's existing tests before propagation. Compare the allowlist in the destination and rerun its tests. Never move project-specific rules back into the framework.
