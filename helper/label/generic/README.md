# Simple label

![Simple label](examples/01_typical/preview.svg)

[Interactive guide](documentation.html) · [All helpers](../../README.md)

# label/generic

Create a one-line identification label.

Avoid when the text spans multiple lines.

## Source files relative to the project root

- [`helper/label/generic/working.py`](working.py)

## Run from the repository root

```sh
python action_helper.py example label/generic
python action_helper.py test label/generic
python action_helper.py docs label/generic
```

## Example input

```yaml
text: PLATE 40 x 20
part_id: example_plate
```

## Expected result

A standalone SVG with an escaped title, BIP39 words and a six-character MD5 prefix.

## Parameters

- text (string, required) Short identifier without line breaks.
- part_id (string, optional) Stable identity for the printed codes. Defaults to the title for a free-text label.

## Selection

```json
{"default": true}
```

## Verification

Verified · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

Pass the same stable part_id to the label and the A4 drawing. Print the first six hexadecimal MD5 characters, including leading zeroes, beside the project's BIP39 phrase. Use short printable titles. Long strings shrink to fit the preview.

## Local dependencies

- [`oomp_labels.py`](../../../oomp_labels.py)
- [`bip_39_wordlist.txt`](../../../bip_39_wordlist.txt)
