# Exploded assembly

![Exploded assembly](examples/01_typical/preview.png)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# blender/exploded

Separate assembly instances along their declared explode_mm offsets.

Avoid when the source is a single fused mesh.

## Source files relative to the project root

- [`helper/blender/exploded/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example blender/exploded
python action_helper.py test blender/exploded
python action_helper.py docs blender/exploded
```

## Example input

```yaml
eye: [1.15, -1.55, 1.85]
spread: 1
```

## Expected result

Orthographic camera, lighting and framing instructions for the Blender worker.

## Parameters

- eye (array, default [1.15, -1.55, 1.85]) Nonzero XYZ direction from target towards camera.
- margin (number, default 1.18, min 1, max 5) Frame size divided by fitted model size.
- transparent (boolean, default False) Remove the floor and use a transparent film.
- exposure (number, default -0.85, min -8, max 8) Exposure adjustment in stops.
- spread (number, default 1, min 0, max 100) Multiplier applied to each instance displacement.

## Selection

```json
{"fields": {"blender_style": ["exploded"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The example validates a camera recipe without starting Blender. The worker fits the projected model bounds at the requested image aspect ratio. Supply separate instances with explode_mm offsets in world coordinates.

## Local dependencies

- [`helper/blender/settings.py`](../../../helper/blender/settings.py)
- [`components/render_printed_pieces.py`](../../../components/render_printed_pieces.py)
- [`helper/blender/pipeline.py`](../../../helper/blender/pipeline.py)
- [`helper/blender/example.py`](../../../helper/blender/example.py)
- [`helper/blender/example.yaml`](../../../helper/blender/example.yaml)
- [`helper/material/palette.yaml`](../../../helper/material/palette.yaml)
