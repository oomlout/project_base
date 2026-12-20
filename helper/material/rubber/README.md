# Rubber grip

![Rubber grip](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# material/rubber

Set the colour and finish of a rubber grip surface in Blender or glTF.

Avoid when a measured spectral response or a transparent material is required.

## Source files relative to the project root

- [`helper/material/rubber/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example material/rubber
python action_helper.py test material/rubber
python action_helper.py docs material/rubber
```

## Example input

```yaml
rgb: [42, 42, 45]
```

## Expected result

sRGB bytes, linear base colour, metallic and roughness factors.

## Parameters

- rgb (array, default [42, 42, 45]) Three integer sRGB channels from 0 to 255.
- metallic (number, default 0, min 0, max 1) Metallic factor.
- roughness (number, default 0.61, min 0, max 1) Surface roughness.

## Selection

```json
{"fields": {"finish": ["rubber"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The preview shows the unlit colour. The example tests byte conversion, default finish and input bounds. Set the colour from a known swatch when matching a specimen.

## Local dependencies

- [`helper/material/settings.py`](../../../helper/material/settings.py)
