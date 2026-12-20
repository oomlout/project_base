"""Deterministic offline documentation. Only metadata and saved previews are read."""

from collections import Counter, defaultdict
from html import escape as esc
import json
from pathlib import Path
from urllib.parse import quote

from .discovery import Registry, ROOT
from .testing import status, write
from .validation import read

HERE = Path(__file__).parent


def page(project, title, body, prefix=""):
    css = (HERE / "style.css").read_text(encoding="utf-8")
    js = (HERE / "browse.js").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {esc(project)}</title><style>{css}</style>
<main><nav><a class="brand" href="{prefix}documentation.html">{esc(project)} / Helpers</a>
<a href="{prefix}documentation.md">AI index</a> <a href="{prefix}documentation.json">JSON</a>
<a href="{prefix}AGENTS.md">Agent guide</a></nav>{body}</main><script>{js}</script></html>
"""


def parameters(data):
    for name, spec in data["inputs"].items():
        constraints = [spec["type"], spec.get("unit", "")]
        if "default" not in spec:
            constraints.append("required" if spec.get("required", True) else "optional")
        constraints.extend(
            f"{k} {spec[k]}" for k in ("default", "min", "max", "choices") if k in spec
        )
        yield name + " (" + ", ".join(filter(None, constraints)) + ") " + spec[
            "description"
        ]


def image(src, title):
    if not src:
        return '<div class="missing">Preview pending</div>'
    return f'<img loading="lazy" alt="{esc(title)}" src="{quote(src)}">'


def sources(h):
    """List the entry point first, then any local implementation modules."""
    names = ["working.py"] + sorted(
        p.name for p in h.directory.glob("*.py")
        if p.name not in {"working.py", "__init__.py"} and not p.name.startswith("test_")
    )
    return [f"helper/{h.key}/{name}" for name in names]


def reference(h, state, notes):
    d, key = h.data, h.key
    locations = "\n".join(
        f"- [`{path}`]({quote(path.split('/')[-1])})" for path in sources(h)
    )
    params = "\n".join("- " + p for p in parameters(d)) or "No arguments."
    dependencies = (
        "\n".join(f"- [`{s}`](../../../{quote(s)})" for s in d.get("dependencies", []))
        or "No extra local files."
    )
    inputs = (
        h.examples[0].read_text(encoding="utf-8").strip()
        if h.examples
        else "# No example"
    )
    return f"""# {key}

{d['use']}

Avoid when {d['avoid']}

## Source files relative to the project root

{locations}

## Run from the repository root

```sh
python action_helper.py example {key}
python action_helper.py test {key}
python action_helper.py docs {key}
```

## Example input

```yaml
{inputs}
```

## Expected result

{d['result']}

## Parameters

{params}

## Selection

```json
{json.dumps(d.get("match", {}), sort_keys=True)}
```

## Verification

{state} · [Tests](test_working.py) · [Source](working.py) · [Metadata](helper.yaml) · [Usage](usage.md)

{notes}

## Local dependencies

{dependencies}
"""


def generate_documentation(
    project_root, helpers=None, formats=("html", "md", "json"), *, check=False
):
    """Refresh selected detail pages and all shared indexes. Return changed paths."""
    index = Registry(project_root)
    folder = index.root / "helper"
    if isinstance(helpers, str):
        helpers = [helpers]
    selected = set(index if helpers is None else helpers)
    for key in selected:
        index.require(key)
    config = read(folder / "project.yaml")
    project = config["name"]
    changes, records, cards = [], [], []
    usage = defaultdict(list)
    parts = []
    unmatched = Counter()
    if index.root != ROOT and (folder / "catalogue.py").exists():
        raise ValueError(
            "Run the documentation generator in the target project to use its local catalogue"
        )
    if index.root == ROOT:
        from helper.catalogue import catalogue

        parts = list(catalogue())
        for part in parts:
            for category, key, _ in index.explain(part):
                if key:
                    usage[key].append(part["id"])
                else:
                    unmatched[category, part.get("taxonomy_2", "other")] += 1

    def save(path, content):
        if path.suffix[1:] in formats and write(path, content, check):
            changes.append(path.relative_to(index.root).as_posix())

    by_category = defaultdict(list)
    for key, h in index.items():
        d, dest, state = h.data, h.directory, status(h)
        category = key.split("/")[0]
        title = esc(d["title"])
        notes_path = dest / "notes.md"
        notes = (
            notes_path.read_text(encoding="utf-8").strip()
            if notes_path.is_file()
            else "Notes missing."
        )
        examples = []
        for path in h.examples:
            source = path.relative_to(dest).as_posix()
            preview = next(
                (
                    p.relative_to(dest).as_posix()
                    for p in sorted(path.parent.glob("preview.*"))
                    if p.suffix in (".svg", ".png", ".webp", ".jpg")
                ),
                "",
            )
            examples.append({"input": source, "preview": preview})
        used = sorted(usage[key])
        paths = sources(h)
        records.append(
            dict(key=key, sources=paths, status=state, examples=examples, used_by=used, **d)
        )
        count = f"{len(used)} matches"
        by_category[category].append((key, state, d["use"], count))
        params = (
            "".join(f"<li>{esc(p)}</li>" for p in parameters(d))
            or "<li>No arguments</li>"
        )
        badge = f'<span class="pill {state}">{state}</span><small>{category.replace("_"," ")}</small>'
        pictures = "".join(
            f'<a href="{e["input"]}">{image(e["preview"],d["title"])}{esc(e["input"])}</a>'
            for e in examples
        )
        gallery = "".join(
            image(key + "/" + e["preview"] if e["preview"] else "", d["title"])
            for e in examples
        )
        search = esc((" ".join(paths) + " " + str(d) + " " + state + " " + " ".join(used)).lower())
        result = esc(d["result"])
        use = esc(d["use"])
        cards.append(f"""<article data-category="{category}" data-text="{search}">
<div>{badge}</div><h2><a href="{key}/documentation.html">{title}</a></h2>
<div data-pane="Helpers Examples">{gallery or image("",title)}</div>
<p data-pane="Helpers">{use}</p>
<a class="location" href="{key}/working.py"><code>{esc(paths[0])}</code></a>
<div data-pane="Examples" hidden><p>{result}</p><code>python action_helper.py example {key}</code></div>
<ul data-pane="Parameters" hidden>{params}</ul>
<div data-pane="Coverage" hidden>{esc(notes)}<pre>{esc(str(d.get('match',{})))}</pre></div>
<div class="links"><a href="{key}/reference.md">AI reference</a>
<a href="{key}/documentation.html#usage">{count}</a></div></article>""")
        if key not in selected:
            continue
        ref = reference(h, state, notes)
        save(dest / "reference.md", ref)
        imgs = "\n".join(
            f'![{d["title"]}]({e["preview"]})' for e in examples if e["preview"]
        )
        save(
            dest / "README.md",
            f'# {d["title"]}\n\n{imgs}\n\n[Interactive guide](documentation.html) · [All helpers](../../README.md)\n\n'
            + ref,
        )
        prefix = config.get("parts", "")
        links = [(p, prefix + quote(p) + "/" if prefix else "") for p in used]
        md = "\n".join(f"- [{p}]({url})" if url else "- " + p for p, url in links)
        save(dest / "usage.md", f"# {key} · {count}\n\n{md}\n")
        items = "".join(
            (
                f'<li><a href="{esc(url)}">{esc(p)}</a></li>'
                if url
                else f"<li>{esc(p)}</li>"
            )
            for p, url in links
        )
        locations = "".join(
            f'<a class="location" href="{quote(path.split("/")[-1])}"><code>{esc(path)}</code></a>'
            for path in paths
        )
        dependencies = "".join(
            f'<a class="location" href="../../../{quote(path)}"><code>{esc(path)}</code></a>'
            for path in d.get("dependencies", [])
        )
        if dependencies:
            dependencies = f"<details><summary>Shared files relative to the project root</summary>{dependencies}</details>"
        body = f"""<header>{badge}<h1>{title}</h1><p>{use}</p><p>Avoid when {esc(d["avoid"])}</p>
<strong>Source files relative to the project root</strong>{locations}{dependencies}</header>
<nav class="bar"><a href="working.py">Source</a><a href="test_working.py">Tests</a>
<a href="helper.yaml">Definition</a><a href="reference.md">Markdown</a><button data-copy>Copy for AI</button><pre hidden>{esc(ref)}</pre></nav>
<section><h2>Examples</h2><div class="grid">{pictures}</div><p>{result}</p>
<pre>python action_helper.py example {key}\npython action_helper.py test {key}</pre></section>
<section><h2>Parameters</h2><ul>{params}</ul><h2>Verification</h2><p>{esc(notes)}</p></section>
<section id="usage"><h2>Used by</h2><details><summary>{count}</summary><ul>{items}</ul></details></section>"""
        save(dest / "documentation.html", page(project, d["title"], body, "../../"))

    summary = f"{len(index)} helpers · {len(by_category)} categories · {sum(r['status']=='Verified' for r in records)} verified · {len(parts):,} record{'' if len(parts)==1 else 's'}"
    md = f"# {project} helpers\n\n{summary}\n\n[Open gallery](documentation.html) · [Agent guide](AGENTS.md) · [Machine index](documentation.json)\n\n"
    coverage = "# Helper coverage\n\nCounts refer to selection rules. A match does not guarantee a generated output. Unmatched records may use existing project code or have no need for that category.\n\n"
    coverage += "| Category | Matched | Unmatched |\n| --- | ---: | ---: |\n"
    for category in index.categories:
        found = sum(len(usage[h.key]) for h in index.groups[category])
        coverage += (
            f"| [{category}]({category}/README.md) | {found} | {len(parts)-found} |\n"
        )
    for category in index.categories:
        gaps = [
            (n, name) for (group, name), n in unmatched.items() if group == category
        ]
        if gaps:
            coverage += (
                f"\n## Unmatched {category}\n\n"
                + "\n".join(f"- {name} ({n})" for n, name in sorted(gaps, reverse=True))
                + "\n"
            )
    save(folder / "coverage.md", coverage)
    md += (
        "[Coverage by category](coverage.md) · [Authoring instructions](AGENTS.md)\n\n"
    )
    if config.get("guide"):
        md += f"[Project guide]({config['guide']})\n\n"
    md += "Search with `python action_helper.py search keyword` or trace a record with `python action_helper.py explain --part ID`. Read the matching reference before editing.\n"
    for group, rows in by_category.items():

        def listing(prefix):
            return "\n".join(
                f"- [{k}]({prefix}{k}/reference.md) · [`helper/{k}/working.py`]({prefix}{k}/working.py) · {s} · {n} · {u}"
                for k, s, u, n in rows
            )

        md += f"\n## {group}\n\n{listing('')}\n"
        save(folder / group / "README.md", f"# {group}\n\n{listing('../')}\n")
    save(folder / "documentation.md", md)
    save(folder / "README.md", md)
    save(
        folder / "documentation.json",
        json.dumps(records, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
    )
    buttons = "".join(
        f'<button data-mode="{s}" class="{("active" if s=="Helpers" else "")}">{s}</button>'
        for s in ("Helpers", "Examples", "Parameters", "Coverage")
    )
    options = "".join(f"<option>{c}</option>" for c in by_category)
    body = f"""<header><small>{esc(project)}</small><h1>Helper library</h1><p>{summary}</p>
<small>File paths start at the project root. This page is <code>helper/documentation.html</code>.</small></header>
<nav>{buttons}<a href="coverage.md">Coverage report</a><span id="count" aria-live="polite"></span></nav>
<div class="bar"><input type="search" id="find" aria-label="Search helpers" placeholder="Search by part, helper, parameter or status">
<select id="category" aria-label="Category"><option value="">All categories</option>{options}</select></div>
<div class="grid">{''.join(cards)}</div>"""
    save(folder / "documentation.html", page(project, "Helper library", body))
    return changes
