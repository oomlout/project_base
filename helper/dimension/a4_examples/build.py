"""Build a PDF from current, checked previews. Never reads another checkout."""

from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from helper._framework.discovery import ROOT, registry
from helper._framework.testing import example


def export_pdf(sources, destination):
    from pypdf import PdfReader, PdfWriter
    pdf = PdfWriter()
    with TemporaryDirectory() as tmp:
        for i, svg in enumerate(sources):
            page = Path(tmp) / f"{i}.pdf"
            subprocess.run(["inkscape", str(svg), "--export-area-page",
                            "--export-filename=" + str(page)], check=True)
            reader = PdfReader(page)
            if len(reader.pages) != 1:
                raise ValueError(f'Expected a single page in {svg}')
            box = reader.pages[0].mediabox
            for points, expected in ((box.width, 297), (box.height, 210)):
                if abs(float(points)*25.4/72 - expected) > 0.02:
                    raise ValueError(f"Unexpected page size in {svg}")
            pdf.add_page(reader.pages[0])
        pdf.add_metadata({"/Title": "Project Base - A4 drawing examples"})
        pdf.write(destination)


def main():
    helpers = registry()
    plate = helpers.require("dimension/plate")
    examples = helpers.require("dimension/a4_examples")
    sources = []
    for helper, inputs in [(plate, plate.directory / "examples/02_a4/input.yaml"),
                           *((examples, path) for path in examples.examples)]:
        example(helper, inputs)
        sources.append(inputs.with_name("preview.svg"))
    target = ROOT / "helper/a4_review.pdf"
    export_pdf(sources, target)
    print(target)


if __name__ == "__main__":
    main()
