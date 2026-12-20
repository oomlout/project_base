# Brushed steel

![Brushed steel](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# material/steel

Set the colour and finish of a brushed steel surface in Blender or glTF.

Avoid when a measured spectral response or a transparent material is required.

## Source files relative to the project root

- [`helper/material/steel/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example material/steel
python action_helper.py test material/steel
python action_helper.py docs material/steel
```

## Example input

```yaml
rgb: [145, 148, 150]
```

## Expected result

sRGB bytes, linear base colour, metallic and roughness factors.

## Parameters

- rgb (array, default [145, 148, 150]) Three integer sRGB channels from 0 to 255.
- metallic (number, default 0.68, min 0, max 1) Metallic factor.
- roughness (number, default 0.4, min 0, max 1) Surface roughness.

## Selection

```json
{"fields": {"finish": ["steel"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The preview shows the unlit colour. The example tests byte conversion, default finish and input bounds. Set the colour from a known swatch when matching a specimen.

## Local dependencies

- [`helper/material/settings.py`](../../../helper/material/settings.py)
