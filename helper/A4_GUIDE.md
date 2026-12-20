# A4 engineering drawings

Open the [four-page print proof](a4_review.pdf) and the [standalone plate](dimension/plate/examples/01_typical/preview.svg). Keep both outputs. All paths below start at the project root.

## Breakout board outlines

[Open the two-page A4 proof](dimension/breakout_board/proofs/breakout_boards.pdf) or browse the [breakout board helper](dimension/breakout_board/documentation.html). These are illustrative board dimensions. Check the original board revision and its tolerances before drilling.

| Example | Hole pattern | Inputs | Focused view | A4 sheet |
| --- | --- | --- | --- | --- |
| 30 × 20 × 1.6 mm | Four Ø3.2 mm holes on 24 × 14 mm centres | [YAML](dimension/breakout_board/examples/01_typical/input.yaml) | [SVG](dimension/breakout_board/examples/01_typical/preview.svg) | [5:1 SVG](dimension/breakout_board/examples/02_four_hole_a4/preview.svg) |
| 38.1 × 25.4 × 1.2 mm | Two Ø2.7 mm holes offset by 29.21 × 16.51 mm | [YAML](dimension/breakout_board/examples/03_offset/input.yaml) | [SVG](dimension/breakout_board/examples/03_offset/preview.svg) | [4:1 SVG](dimension/breakout_board/examples/04_offset_a4/preview.svg) |

Use `shape: breakout_board` in the selection record. Provide absolute hole centres as `[X, Y]` pairs in millimetres, viewed from the top. Use KiCad top-view axes. The board-local origin is the intersection of the left and top board limits, even when the corner is rounded. X increases right and Y increases down. KiCad's page origin can be outside the board. For page coordinates, subtract the outline's minimum X and Y from each hole centre to get board-local coordinates. The first pair is H1 and the following pairs keep their input order. The table lists each centre from the same origin. For example, the offset board has H1 at (3.81, 20.32) mm and H2 at (33.02, 3.81) mm. From H1 to H2, the change is +29.21 mm in X and −16.51 mm in Y.

```python
from helper._framework.discovery import registry

draw = registry().require("dimension/breakout_board")
board = dict(part_id="example_breakout_30x20", width=30, height=20,
             thickness=1.6, corner_radius=3, hole_diameter=3.2,
             holes=[[3, 17], [27, 17], [27, 3], [3, 3]])
focused_svg = draw.run(**board)
a4_svg = draw.run(**board, paper="a4")
```

The focused drawing and the sheet share one plan. The A4 drawing adds an angled view, a table of absolute X and Y positions and diameters, and a 1:1 check outline. Print at 100% on landscape A4. Only the small inset is actual size. The main view uses the title block scale.

Use [working.py](dimension/breakout_board/working.py) for input validation, [views.py](dimension/breakout_board/views.py) for the dimension lanes and hole table, and [projection.py](dimension/breakout_board/projection.py) for the angled view. The layout supports four holes on a rectangular grid or two diagonally opposite holes of a single diameter. It rejects holes that touch an edge, overlap or leave too little room for the dimensions. For another layout, add tests for it before changing these rules.

Run these commands from the project root to update both pairs of examples. The last command uses Inkscape, pypdf and Poppler's pdftoppm to make the PDF and PNG previews. SVG generation only needs the starter dependencies.

```powershell
python action_helper.py examples dimension/breakout_board
python action_helper.py test dimension/breakout_board
python action_helper.py docs
python -m helper.dimension.breakout_board.build
```

## Worked examples

| Sheet | Example code | What to reuse |
| --- | --- | --- |
| [Plate guide](dimension/plate/examples/02_a4/preview.svg) | [sheet.py](dimension/plate/sheet.py) | Uniform fit, fixed stroke weights, dimension clearances and a 50 mm calibration bar |
| [DC-022B at 5:1](dimension/a4_examples/examples/01_socket/preview.svg) | [jack.py](dimension/a4_examples/jack.py) | Orthographic views, leaders, terminal references, nut, round and double-D openings |
| [0603 at 100:1](dimension/a4_examples/examples/02_resistor/preview.svg) | [resistor.py](dimension/a4_examples/resistor.py) | Small features, supplier tolerances, markings and electrical data |
| [Drawer labels at 1:1](dimension/a4_examples/examples/03_labels/preview.svg) | [labels.py](dimension/a4_examples/labels.py) and [drawer/working.py](label/drawer/working.py) | Actual-size comparison, two label sizes and paired identifiers |

The gallery examples in `helper/dimension/a4_examples/` are selected explicitly. They have no catalogue matches. They keep the original electronics project title and its three-word phrases so that the proof can be compared with the approved drawings. Replace the part data, evidence, project title and IDs when making a new helper. Check the specific manufacturer's dimensions. The socket's double-D profile is nominal and needs clearance for cutting.

The two local `view.path` files contain only the visible projected CAD edges for the NTS views. All dimensions, notes, symbols and other views are drawn in Python. To project a different solid with CadQuery installed, use [projection.py](dimension/a4_examples/projection.py). The last four arguments give the centre and maximum width and height in paper millimetres.

```python
import cadquery as cq
from helper.dimension.a4_examples.projection import project

plate = cq.Workplane().box(40, 20, 2).val()
edges = project(plate, (1.1, -1.5, 1), 251, 49, 67, 60)
# Draw with sheet.path(edges) and caption the view NTS.
```

## Create both formats and a label

Run this example from the project root. The three results are SVG strings. Use the same stable identity for every format. Select `label_style: drawer` for automatic drawer helper selection or call it directly. The generic label stays the default.

```python
from helper._framework.discovery import registry

plate = registry().require("dimension/plate")
part = dict(part_id="example_plate", width=40, height=20)
standalone = plate.run(**part)
print_sheet = plate.run(**part, paper="a4")
label = registry().require("label/drawer").run(
    part_id=part["part_id"], heading="PLATE", package="40 x 20 mm",
    primary="2 mm", details=["Rectangular plate"], size="1_5x1",
)
```

Use `1_5x1` for 38.1 × 25.4 mm and `3x2` for 76.2 × 50.8 mm. Both show the MD5 prefix, including leading zeroes. The drawer helper defaults to four BIP39 words. Pass `word_count=3` when reproducing the electronics labels. Verify Arial Narrow Bold is available for printing. The starter includes advance widths for printable ASCII so SVG generation works without a font engine.

## Add the sheet around the part

1. Keep the geometry in millimetres. Identify the source for each view, overall dimension, tolerance, clearance and rating. Include the reference and any limitations in the drawing notes. Use orthographic views for measured features. Label an illustrative projection **NTS** (not to scale).
2. Start with [helper/dimension/a4.py](dimension/a4.py) and [helper/dimension/plate/sheet.py](dimension/plate/sheet.py). Use a white 297 × 210 mm SVG at `viewBox="0 0 297 210"`. The frame is inset 6 mm. Reserve y = 170–204 mm for the title block. Split the region above it into only the boxes the part needs. Typical contents include front, side, mounting detail, isometric view and connections.
3. Reserve clear space for captions, arrowheads, dimension values and extension lines **before** fitting each view. Call `fit_scale(width, height, available_w, available_h)` on the remaining rectangle. Take the smallest returned value across views sharing the title scale. Multiply geometry by that factor on both axes and centre it. The 40 × 20 plate occupies 160 × 80 mm at 4:1. A tall plate may need a different factor. If detail disappears, add an enlarged view with its own scale.
4. Draw annotations directly in paper millimetres. Show true values with their source precision. Keep the frame, typography, arrows and line weights fixed. Use the supplied `horizontal`, `vertical`, `leader` and `axis` methods. Leave 1.8 mm at a straight edge and extend 1.6 mm beyond the dimension. At circle tangencies, offset the edge outward by `tangent_inset(radius_on_paper)` before calling the dimension function. Centre lines pass through the feature. A leader arrow points to its feature.
5. Call `Sheet.finish` with the project, part title, variant, notes, scale and stable identity. Keep titles clear of the symbol. Print the first six hexadecimal MD5 characters in uppercase with leading zeroes alongside the project's BIP39 words. Give the same `part_id` to [helper/label/generic](label/generic/working.py). The starter uses four words. Preserve each project's established phrase length.
6. Keep the existing standalone routine as the default. Request `paper="a4"` explicitly and save the result in a sibling file, for example `drawing_a4.svg`. Avoid stretching a finished standalone SVG to fill a page. When geometry is schematic, use NTS and only show verified dimensions.

| Printed feature | Weight |
| --- | ---: |
| Outer frame, 3 mm corner radius | 3 pt |
| Internal box rules | 1.1 pt |
| Visible outline | 0.60 mm |
| Detail | 0.35 mm |
| Dimension, extension and leader | 0.23 mm |
| Chain centre line | 0.18 mm |

The print style follows the OOBB assembly guide in `oomlout_oobb_version_5/ASSEMBLY_INSTRUCTIONS_GUIDE.md`. Use black on white, Segoe UI for titles and Consolas for measurements. The [local source artwork](dimension/oomlout-LOGO-unshaded-vector.svg) comes from `oomlout_media/logos/logo_vector_unshaded/`, SHA-256 `72918ba326599a1e6ae495ae4cabb51cc7a462035d35ee30de984229e30d9d67`. Only the first three closed subpaths form the black symbol. The drawings have no external dependencies on those repositories.

## Check before publishing

Run from the root of this project.

```powershell
python action_helper.py examples
python action_helper.py test
python action_helper.py docs
python action_helper.py docs --check
```

To rebuild `helper/a4_review.pdf`, run `python -m helper.dimension.a4_examples.build` from the project root. This optional command requires Inkscape on PATH and pypdf. It verifies that previews are current and each exported page is 297 × 210 mm. Reading the PDF, browsing the gallery and generating SVG examples require no CAD software or sibling checkouts.

Inspect the test page at actual size. The 50 mm bar must measure 50 mm on paper with landscape A4 and scaling disabled. Check every view for clipped arrows, intersecting text, duplicate dimensions, tiny gaps, incorrect scale and missing identifiers. Compare the original standalone output. Review a complex part and a small part before enabling a batch.
