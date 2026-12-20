# Solid plate

![Solid plate](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# three_d/plate

Build eight vertices and six outward faces for a rectangular plate.

Avoid when a manufactured solid or native CAD export is required.

## Source files relative to the project root

- [`helper/three_d/plate/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example three_d/plate
python action_helper.py test three_d/plate
python action_helper.py docs three_d/plate
```

## Example input

```yaml
width: 40
height: 20
thickness: 5
```

## Expected result

Vertices in mm and zero-based quadrilateral face indices.

## Parameters

- width (number, mm, required, min 0.1, max 1000) Width of the plate.
- height (number, mm, required, min 0.1, max 1000) Height of the plate.
- thickness (number, mm, required, min 0.1, max 1000) Thickness of the plate.

## Selection

```json
{"fields": {"shape": ["plate"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

Check the extents along all three axes. The preview is an oblique projection.

## Local dependencies

No extra local files.
