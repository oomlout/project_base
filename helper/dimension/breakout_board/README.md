# Breakout board mounting drawing

![Breakout board mounting drawing](examples/01_typical/preview.svg)
![Breakout board mounting drawing](examples/02_four_hole_a4/preview.svg)
![Breakout board mounting drawing](examples/03_offset/preview.svg)
![Breakout board mounting drawing](examples/04_offset_a4/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# dimension/breakout_board

Show a rounded rectangular PCB outline with four corner holes or two diagonally opposite holes.

Avoid when slots, irregular edges, mixed hole diameters or layouts needing more than two rows or columns.

## Source files relative to the project root

- [`helper/dimension/breakout_board/working.py`](working.py)
- [`helper/dimension/breakout_board/build.py`](build.py)
- [`helper/dimension/breakout_board/projection.py`](projection.py)
- [`helper/dimension/breakout_board/views.py`](views.py)

## Run from the repository root

```sh
python action_helper.py example dimension/breakout_board
python action_helper.py test dimension/breakout_board
python action_helper.py docs dimension/breakout_board
```

## Example input

```yaml
part_id: example_breakout_30x20
width: 30
height: 20
thickness: 1.6
corner_radius: 3
hole_diameter: 3.2
holes: [[3, 17], [27, 17], [27, 3], [3, 3]]
```

## Expected result

A focused dimensioned SVG by default or a companion A4 drawing with a hole table and a 1 to 1 outline.

## Parameters

- part_id (string, required) Stable board identity for the MD5 prefix and BIP39 words.
- width (number, mm, required, min 10, max 64) Overall X dimension.
- height (number, mm, required, min 8, max 32) Overall Y dimension.
- thickness (number, mm, required, min 0.2, max 3.2) Bare PCB thickness.
- corner_radius (number, mm, required, min 0, max 8) Radius at all four corners.
- hole_diameter (number, mm, required, min 0.5, max 8) Finished diameter of each mounting hole.
- holes (array, required) Ordered pairs [X, Y] in mm from the upper left of the board, with KiCad axes (+X right, +Y down). Input order sets H1 through H4.
- paper (string, default standalone, choices ['standalone', 'a4']) Choose the standalone detail or the full drawing sheet.

## Selection

```json
{"fields": {"shape": ["breakout_board"]}}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

Use KiCad top-view axes in millimetres. Set the local origin (0, 0) at the intersection of the left and top bounding lines. X increases right and Y increases down. When importing KiCad page coordinates, subtract the board's minimum X and minimum Y from each centre. List hole centres in the intended H1 to H4 order. Use two diagonal holes or four holes on a two-column, two-row grid. The outline, hole centre marks and pitch dimensions appear in both outputs. The A4 sheet adds a coordinate table, angled view and a 1:1 print check. Pass the same record to both formats and keep both SVG files. See helper/A4_GUIDE.md. These examples are illustrative. Verify the board revision, hole sizes and tolerances before fabrication.

## Local dependencies

- [`helper/dimension/a4_examples/build.py`](../../../helper/dimension/a4_examples/build.py)
- [`helper/dimension/a4.py`](../../../helper/dimension/a4.py)
- [`helper/dimension/oomlout-LOGO-unshaded-vector.svg`](../../../helper/dimension/oomlout-LOGO-unshaded-vector.svg)
- [`oomp_labels.py`](../../../oomp_labels.py)
- [`bip_39_wordlist.txt`](../../../bip_39_wordlist.txt)
