# Printed PLA

![Printed PLA](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# material/printed_pla

Set the colour and finish of a printed pla surface in Blender or glTF.

Avoid when a measured spectral response or a transparent material is required.

## Source files relative to the project root

- [`helper/material/printed_pla/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example material/printed_pla
python action_helper.py test material/printed_pla
python action_helper.py docs material/printed_pla
```

## Example input

```yaml
rgb: [0, 177, 183]
```

## Expected result

sRGB bytes, linear base colour, metallic and roughness factors.

## Parameters

- rgb (array, default [0, 177, 183]) Three integer sRGB channels from 0 to 255.
- metallic (number, default 0, min 0, max 1) Metallic factor.
- roughness (number, default 0.4, min 0, max 1) Surface roughness.

## Selection

```json
{"fields": {"finish": ["printed_pla"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The preview shows the unlit colour. The example tests byte conversion, default finish and input bounds. Set the colour from a known swatch when matching a specimen.

## Local dependencies

- [`helper/material/settings.py`](../../../helper/material/settings.py)
