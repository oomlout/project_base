"""Browse, run and document local helpers."""

import argparse
import json
import webbrowser

from helper._framework.discovery import ROOT, registry
from helper._framework.testing import example, status, test
from helper._framework.validation import read


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    commands.add_parser("search").add_argument("query")
    commands.add_parser("describe").add_argument("key")
    commands.add_parser("explain").add_argument("--part", required=True)
    run = commands.add_parser("example")
    run.add_argument("key")
    run.add_argument(
        "--input", help="YAML input to use instead of the included example"
    )
    for name in ("examples", "test", "docs"):
        sub = commands.add_parser(name)
        sub.add_argument("key", nargs="?")
        if name == "docs":
            sub.add_argument("--check", action="store_true")
            sub.add_argument("--open", action="store_true")
        else:
            sub.add_argument("--changed", action="store_true")
    args = parser.parse_args(argv)
    if args.command in ("example", "examples", "test", "describe") and args.key:
        if not registry().require(args.key).examples:
            raise ValueError(f"No examples found for {args.key}")
    index = registry()
    key = getattr(args, "key", None)
    selected = [index.require(key)] if key else list(index.values())
    if args.command == "explain":
        from helper.catalogue import lookup

        for category, match, reason in index.explain(lookup(args.part)):
            print(category, match or "-", reason)
    elif args.command == "describe":
        print((selected[0].directory / "reference.md").read_text(encoding="utf-8"))
    elif args.command == "docs":
        from helper._framework.documentation import generate_documentation

        changes = generate_documentation(ROOT, [key] if key else None, check=args.check)
        print(f"{len(changes)} documentation changes")
        if args.check and changes:
            print(*changes, sep="\n")
            return 1
        if args.open:
            webbrowser.open(
                (
                    (selected[0].directory if key else ROOT / "helper")
                    / "documentation.html"
                ).as_uri()
            )
    elif args.command == "example":
        helper = selected[0]
        result = (
            helper.run(**read(ROOT / args.input))
            if args.input
            else example(helper, helper.examples[0])
        )
        print(json.dumps(result, indent=2, default=str))
    elif args.command in ("test", "examples"):
        failed = []
        for helper in selected:
            if args.changed and status(helper) == "Verified":
                continue
            print(helper.key, flush=True)
            if args.command == "test":
                if not test(helper):
                    failed.append(helper.key)
            else:
                for path in helper.examples:
                    example(helper, path, refresh=True)
        if failed:
            print("Failed", *failed)
            return 1
    else:
        words = getattr(args, "query", "").lower().split()
        for helper in selected:
            if all(w in (helper.key + " " + str(helper.data)).lower() for w in words):
                print(helper.key, "-", helper.data["title"])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error
