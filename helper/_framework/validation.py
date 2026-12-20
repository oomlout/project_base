"""Validate data before any helper code is loaded."""

import math
from pathlib import Path

import yaml


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(
                f"Duplicate mapping key near line {node.start_mark.line + 1}"
            )
        return result


def read(path):
    try:
        data = yaml.load(path.read_text(encoding="utf-8-sig"), Loader=Loader)
        if not isinstance(data, dict):
            raise ValueError("Expected a mapping")
        return data
    except (ValueError, yaml.YAMLError) as error:
        raise ValueError(f"{path}: {error}") from error


def local(root, name):
    if (
        not isinstance(name, str)
        or Path(name).is_absolute()
        or ".." in Path(name).parts
    ):
        raise ValueError(f"Invalid project path {name!r}")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Outside project: {name}")
    return path


TYPES = {
    "number": (int, float),
    "integer": (int,),
    "string": (str,),
    "boolean": (bool,),
    "mapping": (dict,),
    "array": (list,),
}


def validate(schema, values):
    extra = set(values).difference(schema)
    if extra:
        raise ValueError(f"Unknown input(s) {extra}")
    result = {}
    for key, spec in schema.items():
        if key not in values and "default" not in spec:
            if spec.get("required", True):
                raise ValueError(f"Missing input {key}")
            continue
        value = values.get(key, spec.get("default"))
        if type(value) not in TYPES[spec["type"]]:
            raise ValueError(f"{key} needs {spec['type']}")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{key} must be finite")
        for bound in ("min", "max"):
            if bound in spec and (
                value < spec[bound] if bound == "min" else value > spec[bound]
            ):
                raise ValueError(
                    f"{key} violates {bound} {spec[bound]} {spec.get('unit', '')}"
                )
        if "choices" in spec and value not in spec["choices"]:
            raise ValueError(f"{key} must be one of {spec['choices']}")
        result[key] = value
    return result


def metadata(key, data, root):
    fields = {
        "title",
        "use",
        "avoid",
        "result",
        "inputs",
        "match",
        "dependencies",
        "tags",
    }
    if extra := data.keys() - fields:
        raise ValueError(f"{key}: unknown fields {extra}")
    for name in ("title", "use", "avoid", "result"):
        if not isinstance(data.get(name), str) or not data[name].strip():
            raise ValueError(f"{key}: missing {name}")
    if not isinstance(data.get("inputs"), dict):
        raise ValueError(f"{key}: missing inputs mapping")
    for name, spec in data["inputs"].items():
        if (
            not isinstance(name, str)
            or not name.isidentifier()
            or not isinstance(spec, dict)
            or spec.get("type") not in TYPES
            or not isinstance(spec.get("description"), str)
            or spec.keys()
            - {
                "description",
                "type",
                "required",
                "default",
                "unit",
                "min",
                "max",
                "choices",
            }
            or type(spec.get("required", True)) is not bool
            or not isinstance(spec.get("unit", ""), str)
        ):
            raise ValueError(f"{key}: invalid input {name}")
        for bound in ("min", "max"):
            if bound in spec and (
                spec["type"] not in ("number", "integer")
                or type(spec[bound]) not in TYPES[spec["type"]]
                or not math.isfinite(spec[bound])
            ):
                raise ValueError(f"{key}: invalid {bound} for {name}")
        if "min" in spec and "max" in spec and spec["min"] > spec["max"]:
            raise ValueError(f"{key}: reversed bounds for {name}")
        if "choices" in spec and (
            not isinstance(spec["choices"], list) or not spec["choices"]
        ):
            raise ValueError(f"{key}: invalid choices for {name}")
        if "default" in spec:
            validate({name: spec}, {})
    for name in ("dependencies", "tags"):
        if not isinstance(data.get(name, []), list) or not all(
            isinstance(s, str) for s in data.get(name, [])
        ):
            raise ValueError(f"{key}: {name} must be a list of strings")
    for path in data.get("dependencies", []):
        local(root, path)
    rule = data.get("match", {})
    if not isinstance(rule, dict) or rule.keys() - {"ids", "fields", "default"}:
        raise ValueError(f"{key}: invalid match")
    if "default" in rule and (rule != {"default": True} or rule["default"] is not True):
        raise ValueError(f"{key}: invalid default")
    if "ids" in rule and (
        not isinstance(rule["ids"], list)
        or not all(isinstance(v, str) for v in rule["ids"])
    ):
        raise ValueError(f"{key}: invalid ids")
    if "fields" in rule:
        if not rule["fields"] or not isinstance(rule["fields"], dict):
            raise ValueError(f"{key}: invalid matching fields")
        for values in rule["fields"].values():
            if (
                not isinstance(values, list)
                or not values
                or not all(type(v) in (str, bool, int) for v in values)
            ):
                raise ValueError(f"{key}: field values must be non-empty lists")
