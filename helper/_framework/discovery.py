"""Discovery reads YAML only. Import the selected module when it runs."""

from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
from pathlib import Path
import re

from .validation import local, metadata, read, validate

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Helper:
    key: str
    directory: Path
    data: dict

    @property
    def examples(self):
        return sorted(self.directory.glob("examples/*/input.yaml"))

    def module(self):
        if self.directory != ROOT / "helper" / self.key:
            raise ValueError("Run helpers from their own checkout")
        return import_module("helper." + self.key.replace("/", ".") + ".working")

    def run(self, **kwargs):
        values = validate(self.data["inputs"], kwargs)
        return self.module().action(**values)


class Registry(dict):
    def __init__(self, project_root=ROOT):
        super().__init__()
        self.root = Path(project_root).resolve()
        folder = self.root / "helper"
        for path in sorted(folder.glob("*/*/helper.yaml")):
            key = path.parent.relative_to(folder).as_posix()
            if any(s.startswith(("_", ".")) for s in key.split("/")):
                continue
            if not re.fullmatch("[a-z][a-z0-9_]*/[a-z][a-z0-9_]*", key):
                raise ValueError(f"Use lowercase helper folders: {key}")
            local(folder, f"{key}/helper.yaml")
            data = read(path)
            metadata(key, data, self.root)
            self[key] = Helper(key, path.parent, data)
        self.categories = sorted({k.split("/")[0] for k in self})
        self.groups = {
            c: [h for k, h in self.items() if k.startswith(c + "/")]
            for c in self.categories
        }

    def require(self, key):
        if key not in self:
            raise ValueError(
                f"Unknown helper {key!r}. Run python action_helper.py list"
            )
        return self[key]

    def select(self, category, part):
        overrides = part.get("helpers", {})
        if not isinstance(overrides, dict):
            raise ValueError("helpers must map categories to helper IDs")
        if category in overrides:
            key = overrides[category]
            if not isinstance(key, str) or not key.startswith(category + "/"):
                raise ValueError(f"Expected a {category} helper, got {key!r}")
            return self.require(key), "explicit"
        matches = {"exact": [], "family": [], "default": []}
        for helper in self.groups.get(category, []):
            rule = helper.data.get("match", {})
            fields = rule.get("fields")
            if part.get("id") in rule.get("ids", []):
                matches["exact"].append(helper)
            elif fields and all(
                part.get(field) in values for field, values in fields.items()
            ):
                matches["family"].append(helper)
            elif rule.get("default"):
                matches["default"].append(helper)
        for reason, candidates in matches.items():
            if len(candidates) > 1:
                raise ValueError(
                    f"Ambiguous {category} for {part.get('id')}: {[h.key for h in candidates]}"
                )
            if candidates:
                return candidates[0], reason
        return None, "unmatched"

    def explain(self, part):
        overrides = part.get("helpers", {})
        if not isinstance(overrides, dict) or overrides.keys() - set(self.categories):
            raise ValueError(f"Unknown helper categories in {overrides}")
        for category in self.categories:
            helper, reason = self.select(category, part)
            yield category, helper.key if helper else None, reason


@lru_cache(maxsize=1)
def registry():
    return Registry()
