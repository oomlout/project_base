# Three-quarter studio

![Three-quarter studio](examples/01_typical/preview.png)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# blender/studio

Show the assembled model with a floor shadow.

Avoid when a perspective camera or a dimensioned drawing is required.

## Source files relative to the project root

- [`helper/blender/studio/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example blender/studio
python action_helper.py test blender/studio
python action_helper.py docs blender/studio
```

## Example input

```yaml
eye: [0.69, -0.28, 1]
```

## Expected result

Orthographic camera, lighting and framing instructions for the Blender worker.

## Parameters

- eye (array, default [0.69, -0.28, 1]) Nonzero XYZ direction from target towards camera.
- margin (number, default 1.18, min 1, max 5) Frame size divided by fitted model size.
- transparent (boolean, default False) Remove the floor and use a transparent film.
- exposure (number, default -0.85, min -8, max 8) Exposure adjustment in stops.

## Selection

```json
{"fields": {"blender_style": ["studio"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The example validates a camera recipe without starting Blender. The worker fits the projected model bounds at the requested image aspect ratio. Use the margin to leave space around the model.

## Local dependencies

- [`helper/blender/settings.py`](../../../helper/blender/settings.py)
- [`components/render_printed_pieces.py`](../../../components/render_printed_pieces.py)
- [`helper/blender/pipeline.py`](../../../helper/blender/pipeline.py)
- [`helper/blender/example.py`](../../../helper/blender/example.py)
- [`helper/blender/example.yaml`](../../../helper/blender/example.yaml)
- [`helper/material/palette.yaml`](../../../helper/material/palette.yaml)
