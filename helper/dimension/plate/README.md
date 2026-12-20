# Plate dimensions

![Plate dimensions](examples/01_typical/preview.svg)
![Plate dimensions](examples/02_a4/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# dimension/plate

Draw the top view of a rectangular plate in millimetres.

Avoid when the outline includes cutouts or fillets.

## Source files relative to the project root

- [`helper/dimension/plate/working.py`](working.py)
- [`helper/dimension/plate/sheet.py`](sheet.py)

## Run from the repository root

```sh
python action_helper.py example dimension/plate
python action_helper.py test dimension/plate
python action_helper.py docs dimension/plate
```

## Example input

```yaml
width: 40
height: 20
```

## Expected result

A standalone SVG by default, or a framed landscape A4 sheet.

## Parameters

- width (number, mm, required, min 0.1, max 1000) Width of the plate.
- height (number, mm, required, min 0.1, max 1000) Height of the plate.
- paper (string, default standalone, choices ['standalone', 'a4']) Keep the standalone drawing and issue A4 separately for print.
- part_id (string, default example_plate) Stable catalogue identifier used for the A4 title block.

## Selection

```json
{"fields": {"shape": ["plate"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

Keep the standalone SVG. For the A4 companion, draw the frame and title block around the views. Reserve space for dimensions, then scale geometry equally on both axes. Keep line weights, label sizes and extension gaps fixed on paper. Check the printed 50 mm bar at actual size. See helper/A4_GUIDE.md.

## Local dependencies

- [`helper/dimension/a4.py`](../../../helper/dimension/a4.py)
- [`helper/dimension/oomlout-LOGO-unshaded-vector.svg`](../../../helper/dimension/oomlout-LOGO-unshaded-vector.svg)
- [`oomp_labels.py`](../../../oomp_labels.py)
- [`bip_39_wordlist.txt`](../../../bip_39_wordlist.txt)
