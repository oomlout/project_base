"""Small, linked previews for human-readable part pages."""
import csv
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote


def label(value):
    return escape(" ".join(str(value or "").split())).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;")


def present(path):
    return path.is_file() and path.stat().st_size > 0


def component_table(norm):
    """Use explicit matches for acceptance. A catalogue ID alone is a candidate."""
    bom = norm/"presentation/bom.csv"
    matches = norm/"oomp/matches.json"
    accepted, candidates = {}, {}
    if present(matches):
        records = json.loads(matches.read_bytes())
        if isinstance(records, dict):
            records = [dict(row, reference=ref) for ref,row in records.get("references", {}).items()]
        for row in records:
            part = row.get("oomp_id") or row.get("proposed_oomp_id")
            if not part:
                continue
            confirmed = row.get("accepted", row.get("status") in ("interface only", "matched", "confirmed", "accepted"))
            group = accepted if confirmed and row.get("oomp_id") else candidates
            group.setdefault(part, []).append(row.get("reference", ""))

    inventory = []
    if present(bom):
        with bom.open(encoding="utf-8-sig", newline="") as stream:
            inventory = list(csv.DictReader(stream))
    rows = []
    listed = set()

    def add(item, marking, part, status):
        name = label(item)
        if marking:
            name += " · " + label(marking)
        if part and re.fullmatch(r"[A-Za-z0-9_-]+", part):
            listed.add(part)
            state = (status or "").lower()
            is_match = ((part in accepted or state in ("matched", "confirmed", "accepted"))
                        and "candidate" not in state and not (part in candidates and part not in accepted))
            refs = ", ".join(filter(None, (accepted if is_match else candidates).get(part, [])))
            name = f"[{name or part}](https://oom.lt/{part})"
            if refs:
                name += f" ({label(refs)})"
            if is_match:
                status = "Matched" if status != "interface model" else "Matched in header model"
            else:
                status = "Candidate — assumed, unverified" if "assumed" in state else "Candidate — unverified"
        rows.append(f"| {name} | {label(status or 'Unmatched')} |")

    for row in inventory:
        if row.get("item"):
            add(row["item"], row.get("marking"), row.get("oomp"), row.get("status",""))
    for part in dict.fromkeys([*accepted, *candidates]):
        if part not in listed:
            add(part, "", part, "")
    if not rows:
        return ""
    return "| Component | Identification |\n| --- | --- |\n" + "\n".join(rows)


def grid(cells):
    """GitHub Markdown tables keep preview links usable in a narrow viewport."""
    if not cells:
        return ""
    count = min(3, len(cells))
    def row(items):
        return "| " + " | ".join(items + [""] * (count-len(items))) + " |"
    # A separate table for each row keeps each caption next to its preview.
    groups = []
    for index in range(0, len(cells), count):
        chunk = cells[index:index+count]
        groups.append("\n".join((row([title for title, _ in chunk]),
                                  row([":---:"] * count), row([body for _, body in chunk]))))
    return "\n\n".join(groups)


def gallery(norm, base=""):
    """base is the path from the current README to the normalized folder."""
    pres = norm/"presentation"
    cells, seen = [], set()

    def add(title, file, thumb, extra=()):
        if not present(pres/file):
            return
        href = base + "presentation/" + quote(file)
        if not present(pres/thumb):
            return
        src = base + "presentation/" + quote(thumb)
        image = f'<a href="{href}"><img src="{src}" width="245" alt="{label(title)}"></a>'
        choices = [(Path(file).suffix[1:].upper(), "presentation/"+file), *extra]
        links = " · ".join(f"[{name}]({base}{quote(path)})" for name, path in choices if present(norm/path))
        cells.append((label(title), image+"<br>"+links))
        seen.update(path for _, path in choices)

    def thumb(key, fallback):
        path = f"previews/{key}.webp"
        return path if present(pres/path) else fallback

    add("Board reference", "contact_sheet.png", thumb("contact_sheet","contact_sheet.png"),
        [("Print A4","presentation/board_reference.pdf")])
    add("Two-page survey","contact_sheet.pdf",thumb("survey","contact_sheet.png"))
    add("Pin map","pinout.csv",thumb("pinout",""))
    views = [
        ("pcb_studio","Studio view",[]),
        ("pcb_3d_populated","Populated board",[]),
        ("pcb_isometric","Assembly",[("STEP","oomp/interface.step")]),
        ("pcb_front","Top view",[("PCB","oomp/working.kicad_pcb")]),
        ("pcb_back","Underside",[]),
        ("dimensions","Mounting plan",[("Bare STEP","oomp/bare.step")]),
        ("dimensions_a4","Dimensioned drawing",[]),
        ("schematic","Schematic",[("KiCad","oomp/working.kicad_sch")]),
    ]
    for key, title, extra in views:
        stem = "images/"+key
        add(title, stem+".png", thumb(key,stem+".png"),
            [("SVG","presentation/"+stem+".svg"), ("PDF","presentation/"+stem+".pdf"), *extra])

    # Discover additional renders and drawings, skipping alternate formats already linked.
    for path in sorted(pres.rglob("*")):
        rel = path.relative_to(pres).as_posix()
        if ("previews" in path.relative_to(pres).parts or "presentation/"+rel in seen or
                path.suffix.lower() not in {".png",".webp",".jpg",".jpeg",".svg",".gif"}):
            continue
        add(path.stem.replace("_"," ").capitalize(), rel, rel)

    files = [
        ("Print A4","presentation/board_reference.pdf"),("Survey PDF","presentation/contact_sheet.pdf"),
        ("Pin map","presentation/pinout.csv"),("Component CSV","presentation/bom.csv"),
        ("KiCad project","oomp/working.kicad_pro"),("PCB","oomp/working.kicad_pcb"),
        ("Schematic","oomp/working.kicad_sch"),("Bare STEP","oomp/bare.step"),
        ("Header STEP","oomp/interface.step"),("Matches","oomp/matches.json"),
        ("DRC","oomp/working.kicad.drc"),("ERC","oomp/working.kicad.erc"),
        ("Interactive BOM","presentation/ibom.html"),("Board explorer","presentation/board_explorer.html"),
    ]
    for path in sorted(pres.rglob("*.pdf")):
        rel = path.relative_to(norm).as_posix()
        if rel not in seen and not any(name == rel for _,name in files):
            files.append((label(path.stem.replace("_"," ")), rel))
    links = " · ".join(f"[{name}]({base}{quote(path)})" for name,path in files
                       if path not in seen and present(norm/path))
    return "\n\n".join(filter(None,(grid(cells),links,component_table(norm))))
