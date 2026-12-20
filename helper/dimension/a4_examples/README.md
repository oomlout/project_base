# A4 mechanical drawing examples

![A4 mechanical drawing examples](examples/01_socket/preview.svg)
![A4 mechanical drawing examples](examples/02_resistor/preview.svg)
![A4 mechanical drawing examples](examples/03_labels/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# dimension/a4_examples

Study a panel-mounted socket, a miniature chip and their actual-size labels.

Avoid when using the demonstration dimensions or identifiers for other components.

## Source files relative to the project root

- [`helper/dimension/a4_examples/working.py`](working.py)
- [`helper/dimension/a4_examples/build.py`](build.py)
- [`helper/dimension/a4_examples/jack.py`](jack.py)
- [`helper/dimension/a4_examples/labels.py`](labels.py)
- [`helper/dimension/a4_examples/projection.py`](projection.py)
- [`helper/dimension/a4_examples/resistor.py`](resistor.py)

## Run from the repository root

```sh
python action_helper.py example dimension/a4_examples
python action_helper.py test dimension/a4_examples
python action_helper.py docs dimension/a4_examples
```

## Example input

```yaml
sample: socket
```

## Expected result

One landscape A4 SVG with boxed views and a scaled drawing or label comparison.

## Parameters

- sample (string, required, choices ['socket', 'resistor', 'labels']) Choose the 5 to 1 socket, 100 to 1 resistor or actual-size labels.

## Selection

```json
{}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

See helper/A4_GUIDE.md and helper/a4_review.pdf. Use jack.py for a multi-view layout, resistor.py for a tiny package and labels.py for actual-size labels. The projects share the print style. These examples reproduce two specific electronics records using local data, three BIP39 words and the six-digit MD5 prefix. The standard plate and labels use four words. Projection paths come from the approved CAD views and carry NTS. The optional projection.py accepts new CadQuery shapes. Review source dimensions and panel clearance before fabricating. Regenerate the PDF with python -m helper.dimension.a4_examples.build.

## Local dependencies

- [`helper/dimension/a4.py`](../../../helper/dimension/a4.py)
- [`helper/dimension/oomlout-LOGO-unshaded-vector.svg`](../../../helper/dimension/oomlout-LOGO-unshaded-vector.svg)
- [`helper/label/drawer/working.py`](../../../helper/label/drawer/working.py)
- [`helper/label/drawer/helper.yaml`](../../../helper/label/drawer/helper.yaml)
- [`oomp_labels.py`](../../../oomp_labels.py)
- [`bip_39_wordlist.txt`](../../../bip_39_wordlist.txt)
