"""Publish independently addressable physical pieces within an OOMP design."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

import yaml
from oomp_labels import printed_codes

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def links(parent, index):
    """Suffix the existing identifiers. A piece has no independent OOMP hash."""
    if type(index) is not int or index < 1:
        raise ValueError("A piece needs a positive integer index")
    alpha, phrase = printed_codes(parent)
    codes = dict(a=alpha, bip=phrase, md5=parent["md5_6"],
                 oomp=parent.get("short_code") or parent.get("oomp_id") or parent["id"])
    result = {}
    for key, value in codes.items():
        if not value or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", str(value)):
            raise ValueError(f"Invalid {key} identifier for {parent['id']}")
        result[key] = f"https://oom.lt/{key}/{value}_{index}"
    if any(len(url.rsplit("/", 1)[1]) > 255 for url in result.values()):
        raise ValueError("Indexed code exceeds the redirect router limit")
    return result


def render_jobs(jobs, **kwargs):
    root = Path(kwargs.get("root", ROOT))
    renderer = root / "components/render_printed_pieces.py"
    cache = root / "build/piece_images"
    cache.mkdir(parents=True, exist_ok=True)
    pending, copies = {}, []
    version = digest(renderer)
    for job in jobs:
        inputs = [(digest(Path(path)), *properties) for path, *properties in job["objects"]]
        key = json.dumps([version, inputs, job["eye"], job.get("size", 820)], sort_keys=True)
        cached = cache / (hashlib.sha256(key.encode()).hexdigest() + ".png")
        if not cached.exists():
            pending[cached] = dict(job, target=str(cached))
        copies.append((cached, Path(job["target"])))
    if pending:
        exe = kwargs.get("blender") or os.getenv("BLENDER_EXE") or "blender"
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            spec = Path(tmp) / "jobs.json"
            spec.write_text(json.dumps(list(pending.values())), encoding="utf-8")
            with (cache/"render.log").open("w") as log:
                subprocess.run([exe, "--background", "--factory-startup", "--python-exit-code", "1",
                                "--python", str(renderer), "--", str(spec)], stdout=log,
                               stderr=subprocess.STDOUT, check=True)
    for source, dest in copies:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or digest(source) != digest(dest):
            shutil.copyfile(source, dest)


def describe(folder, pieces):
    parent = yaml.safe_load((folder / "working.yaml").read_bytes())
    if parent["id"] != folder.name:
        raise ValueError(f"Parent ID mismatch in {folder}")
    rows = []
    seen = set()
    # Preserve the identity even if an individual leaf was accidentally removed.
    manifest = folder / "pieces.json"
    previous_roles = ({row["index"]: row["role"] for row in json.loads(manifest.read_bytes())}
                      if manifest.exists() else {})
    for spec in pieces:
        index = spec["index"]
        urls = links(parent, index)
        if index in seen:
            raise ValueError(f"Duplicate piece index {index}")
        seen.add(index)
        role = spec["role"]
        if not re.fullmatch(r"[a-zA-Z0-9_]+", role):
            raise ValueError(role)
        if previous_roles.get(index, role) != role:
            raise ValueError(f"Refusing to reassign part_{index}")
        label = spec.get("name") or role.replace("_", " ").capitalize()
        leaf = folder / f"part_{index}"
        if leaf.is_symlink() or (hasattr(leaf, "is_junction") and leaf.is_junction()):
            raise ValueError(leaf)
        if leaf.exists() and any(leaf.iterdir()):
            previous = yaml.safe_load((leaf/"piece.yaml").read_bytes())
            if (previous["parent"], previous["role"], previous["index"]) != (folder.name, role, index):
                raise ValueError(f"Refusing to reassign {leaf}")
        rows.append(dict(parent=folder.name, index=index, role=role, name=label,
                         folder=leaf.name, plate=spec.get("plate", 1), links=urls))
    if previous_roles.keys() - seen:
        raise ValueError(f"Review retired piece before rebuilding: {folder}")
    for old in folder.glob("part_*/piece.yaml"):
        if old.parent.name not in {r["folder"] for r in rows}:
            raise ValueError(f"Review retired piece before rebuilding: {old}")
    return rows


def publish(folder, pieces, **kwargs):
    """Use the parent exporter's standalone, print-oriented role files."""
    colors = kwargs.get("colors", {1:"black", 2:"teal", 3:"yellow"})
    folder = Path(folder).resolve()
    pieces = list(pieces)
    rows = describe(folder, pieces)
    jobs = []
    sources = {}
    for row, spec in zip(rows, pieces, strict=True):
        stem = spec.get("source", "3dpr_" + row["role"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+", stem) or (stem == "3dpr" and len(rows) != 1):
            raise ValueError(f"Expected one standalone source per physical piece: {stem}")
        sources[row["index"]] = stem
        for ext in ("scad", "stl"):
            source = folder / f"{stem}.{ext}"
            if not source.is_file() or not source.stat().st_size:
                raise ValueError(f"Missing piece export: {source}")
        path = folder / f"{stem}.stl"
        color = spec.get("color") or colors[spec.get("slot", 2)]
        jobs.append(dict(eye=spec.get("eye", [1.15,-1.55,1.85]),
                         objects=[[str(path), color, [0,0,0], [0,0,0]]]))
    # Stage the renders so a failed Blender run leaves published folders intact.
    with tempfile.TemporaryDirectory() as staging:
        for row, job in zip(rows, jobs, strict=True):
            job["target"] = str(Path(staging) / (row["folder"] + ".png"))
        render_jobs(jobs, **kwargs)
        for row, job in zip(rows, jobs, strict=True):
            leaf = folder / row["folder"]
            leaf.mkdir(exist_ok=True)
            (leaf/"piece.yaml").write_text(yaml.safe_dump(row, sort_keys=False, allow_unicode=True), encoding="utf-8")
            shutil.copyfile(job["target"], leaf/"3dpr.png")
    return write_exports(folder, rows, sources)


def write_exports(folder, rows, sources):
    for row in rows:
        leaf = folder / row["folder"]
        for ext in ("scad", "stl"):
            source = folder / f"{sources[row['index']]}.{ext}"
            dest = leaf / f"3dpr.{ext}"
            shutil.copyfile(source, dest)
            if digest(source) != digest(dest):
                raise ValueError(dest)
        urls = row["links"]
        text = f"""# {row['name']}

[Complete design and assembly](../) · Piece {row['index']} · Plate {row['plate']}

[<img src="3dpr.png" width="320" alt="{row['name']}">](3dpr.png)

[Printable STL](3dpr.stl) · [OpenSCAD source](3dpr.scad) · [Piece record](piece.yaml)

| Code | Short link |
| --- | --- |
"""
        for key, title in (("a", "Alpha (6 characters)"), ("bip", "BIP39 (4 words)"), ("md5", "MD5"), ("oomp", "OOMP")):
            text += f"| {title} | [{urls[key].removeprefix('https://')}]({urls[key]}) |\n"
        (leaf/"README.md").write_text(text, encoding="utf-8")
    (folder/"pieces.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    return rows


def book_part(row, project_url):
    """Build a standalone record for both the Parts sheet and step panels."""
    identity = f"{row['parent']}/{row['folder']}"
    url = row["links"]["a"]
    return dict(key=row["role"], id=identity, name=row["name"], quantity=1,
                index=row["index"], md5_6_alpha=url.rsplit("/", 1)[1],
                short_url=url, short_label=url.removeprefix("https://"),
                links=row["links"], identity_source=f"{project_url}/tree/main/parts/{identity}")


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    selected = kwargs.get("filter") or ""
    for path in sorted((root/"parts").glob("*/working.yaml")):
        if selected and selected not in path.parent.name:
            continue
        contents = path.read_bytes()
        if b"printed_pieces:" not in contents:
            continue
        data = yaml.safe_load(contents)
        pieces = (data.get("oobb_details") or {}).get("printed_pieces")
        if pieces:
            publish(path.parent, pieces, **kwargs)


if __name__ == "__main__":
    main()
