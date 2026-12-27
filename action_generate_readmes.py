"""Refresh the two landing pages for each built part without running CAD tools."""
from hashlib import sha256
from html import escape
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

import yaml
from readme_gallery import gallery, grid

ROOT = Path(__file__).resolve().parent
START = "<!-- oomp:readme:start -->"
END = "<!-- oomp:readme:end -->"
NOTICE = "AI-generated reference, made primarily for reuse with AI tools. Check the details against the physical part."


def update(path, body):
    """Only replace our generated block. Keep hand-written text outside it."""
    prior = path.read_text(encoding="utf-8") if path.exists() else ""
    block = f"{START}\n{body.strip()}\n{END}"
    if START in prior or END in prior:
        if prior.count(START) != 1 or prior.count(END) != 1 or prior.index(END) < prior.index(START):
            raise ValueError(f"Check README markers in {path}")
        text = prior.split(START)[0] + block + prior.split(END)[1]
    else:
        text = (prior.rstrip() + "\n\n" if prior else "") + block + "\n"
    if text != prior:
        path.write_text(text, encoding="utf-8")


def links(folder, entries):
    return " · ".join(f"[{label}]({quote(name)})" for label, name in entries
                       if (folder/name).is_file() and (folder/name).stat().st_size)


def plain(value):
    return escape(" ".join(str(value).split())).replace("[", "&#91;").replace("]", "&#93;")


def part_pages(folder, source, data):
    title = plain(data.get("title") or data.get("name_proper") or folder.name.replace("_", " ").capitalize())
    norm = folder/"oomp_normalized"
    prefix = "oomp_normalized/"
    pres = prefix+"presentation/"
    cad = prefix+"oomp/"
    hero = next((p for p in (pres+"contact_sheet.png", pres+"images/pcb_studio.png",
                              pres+"images/pcb_3d_populated.png", pres+"images/pcb_isometric.png",
                              "true.png", "3dpr.png", "working.png") if (folder/p).is_file()), None)
    human = [f"# {title}", NOTICE, "[AI notes](README_AI.md) · [Project overview](../../README.md)"]
    tech = [f"# {title} · AI notes", f"Part ID `{folder.name}`",
            "[Part overview](README.md) · [Project workflow](../../README_AI.md)"]
    if source.is_file():
        tech.append(f"Edit the [source definition](../../config/part_details/{folder.name}/working.yaml). "
                    "Preserve taxonomy, evidence and unrelated fields.")
    else:
        tech.append("Check [legacy inputs](../../working_manual.yaml) before editing this part.")
    tech.append(links(folder, [("Populated record", "../../parts_source/"+folder.name+"/working.yaml"),
                               ("Generated record", "working.yaml"), ("Output hashes", prefix+"generated.json")]))
    marker = norm/"definition.sha256"
    if source.is_file() and marker.exists() and marker.read_text().strip() != sha256(source.read_bytes()).hexdigest():
        human.append("**The source changed after generation. Rebuild before using these files.**")
        tech.append("The source hash differs from the build record. Regenerate before relying on the outputs.")
    if data.get("variant"):
        human.append(plain(data["variant"]))
    if (norm/"oomp/interface.step").is_file():
        human.append("This model shows the board outline and headers only. Verify the mounting pattern and pinout on a sample before use.")
    if norm.is_dir():
        human.append(gallery(norm, prefix))
    else:
        previews = []
        for file in sorted(folder.iterdir()):
            if file.is_file() and file.suffix.lower() in {".png",".jpg",".jpeg",".webp",".svg",".gif"}:
                url = quote(file.name)
                caption = plain(file.stem.replace("_"," ")).replace("|","&#124;")
                previews.append((caption, f'<a href="{url}"><img src="{url}" width="245" alt="{caption}"></a>'))
        human.append(grid(previews))
    human.append(links(folder, [("STEP", "true.step"), ("STL", "3dpr.stl"), ("OpenSCAD", "3dpr.scad"),
                                ("Drawing", "working.svg"), ("Package notes", prefix+"README.md")]))
    if norm.is_dir():
        tech.extend(["## Source and build",
                     links(folder, [("Manifest", prefix+"original/source_manifest.yaml"),
                                    ("Original PCB", prefix+"original/working.kicad_pcb"),
                                    ("Converted PCB", prefix+"original_converted/working.kicad_pcb"),
                                    ("OOMP project", cad+"working.kicad_pro"),
                                    ("Matches", cad+"matches.json"), ("Footprint table", cad+"fp-lib-table"),
                                    ("Library licence", cad+"libraries/LICENSE.md")])])
        manifest = norm/"original/source_manifest.yaml"
        if manifest.is_file():
            record = yaml.safe_load(manifest.read_bytes()) or {}
            if record.get("origin"):
                tech.append("Source origin — "+plain(record["origin"])+". "+plain(record.get("scope","")))
        if (folder.parents[1]/"action_generate_breakout.py").is_file():
            tech.append(f"Rebuild from the repository root with `py -3.12 action_generate_breakout.py {folder.name}`.")
        tech.append("## Evidence and checks")
        for key in ("identity_evidence","geometry_evidence","coordinate_system"):
            if data.get(key):
                tech.append(plain(data[key]))
        for group, keys in (("interface", ("numbering","orientation","row_order")),
                            ("electronics", ("placement_assumption","matching_notes","unknowns"))):
            details = data.get(group) or {}
            tech.append(" ".join(plain(details[k]) for k in keys if details.get(k)))
        tech.append(links(folder, [("Pin numbers and local pads", pres+"pinout.csv"),
                                   ("Component evidence", pres+"bom.csv"),
                                   ("Board checks", cad+"working.kicad.drc"),
                                   ("Electrical checks", cad+"working.kicad.erc")]))
        pending = [key for key in ("board_revision","measurements","component_review","connections",
                                    "continuity_review","pinout_review","schematic_review","verification")
                   if key in data and not data[key]]
        if pending:
            tech.append("Still open in the source record — " + ", ".join(f"`{k}`" for k in pending) + ".")
    else:
        tech.append("Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.")
    for name, sections in [("README.md", human), ("README_AI.md", tech)]:
        update(folder/name, "\n\n".join(s for s in sections if s))
    return title, hero


def generate(root=ROOT, only=None, *, render=False):
    entries = []
    for path in sorted((root/"parts").glob("*/working.yaml")):
        folder = path.parent
        source = root/"config/part_details"/folder.name/"working.yaml"
        if not source.is_file() and not (folder/"oomp_normalized").is_dir():
            continue
        data = yaml.safe_load((source if source.is_file() else path).read_bytes())
        if only is None or folder.name == only:
            title, hero = part_pages(folder, source, data)
        else:
            title = plain(data.get("title") or folder.name.replace("_"," "))
            hero = "oomp_normalized/presentation/contact_sheet.png"
        if (folder/"README.md").is_file():
            entries.append((folder, title, hero))
    landing = root/"README.md"
    if landing.is_file() and START in landing.read_text(encoding="utf-8"):
        overview = []
        for folder, title, hero in entries:
            rel = "parts/"+quote(folder.name)+"/"
            line = f"[{title}]({rel}README.md)"
            if (folder/"oomp_normalized/presentation/board_reference.pdf").is_file():
                line += f" · [Print A4]({rel}oomp_normalized/presentation/board_reference.pdf)"
            overview.append(line)
            norm = folder/"oomp_normalized"
            if len(entries)==1 and norm.is_dir():
                overview.append(gallery(norm, rel+"oomp_normalized/"))
            elif hero and (folder/hero).is_file():
                preview = "oomp_normalized/presentation/previews/contact_sheet.webp"
                src = preview if (folder/preview).is_file() else hero
                overview.append(f'<a href="{rel}{hero}"><img src="{rel}{src}" width="245" alt="{title}"></a>')
        update(landing, "\n\n".join(overview) or "No parts have been generated yet.")


    # Use the project's own templates even when invoked from another directory.
    if (root/"working_ai.yaml").is_file():
        subprocess.run([sys.executable, "-B", "working_showcase.py",
                        *(["--render"] if render else [])], cwd=root, check=True)


if __name__ == "__main__":
    generate()
