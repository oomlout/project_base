# Moulded plastic

![Moulded plastic](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# material/plastic

Set the colour and finish of a moulded plastic surface in Blender or glTF.

Avoid when a measured spectral response or a transparent material is required.

## Source files relative to the project root

- [`helper/material/plastic/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example material/plastic
python action_helper.py test material/plastic
python action_helper.py docs material/plastic
```

## Example input

```yaml
rgb: [249, 191, 12]
```

## Expected result

sRGB bytes, linear base colour, metallic and roughness factors.

## Parameters

- rgb (array, default [249, 191, 12]) Three integer sRGB channels from 0 to 255.
- metallic (number, default 0, min 0, max 1) Metallic factor.
- roughness (number, default 0.33, min 0, max 1) Surface roughness.

## Selection

```json
{"fields": {"finish": ["plastic"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

The preview shows the unlit colour. The example tests byte conversion, default finish and input bounds. Set the colour from a known swatch when matching a specimen.

## Local dependencies

- [`helper/material/settings.py`](../../../helper/material/settings.py)
