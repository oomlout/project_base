"""Read project part definitions for population, helper selection and Add Item."""
from pathlib import Path

import yaml

from webserver.config_app import TAXONOMY_FIELD_COUNT, taxonomy_key
from webserver.services.source_writer import ValidationError, load_manual_options, write_yaml_atomically
from webserver.services.taxonomy_builder import build_part_id, slugify


SOURCE = Path("config/part_details")
TAXONOMY = tuple(taxonomy_key(level) for level in range(1, TAXONOMY_FIELD_COUNT + 1))


def manual_part(option, index=None):
    """Convert a form or legacy option to a standalone definition."""
    part = dict(option)
    for key in TAXONOMY:
        if part.get(key):
            part[key] = slugify(part[key])

    if not any(part.get(key) for key in TAXONOMY):
        if part.get("type_name") == "hole_cover":
            segments = ["oobb", "part", "hole_cover"]
            for field in ("diameter", "depth", "hole_top_diameter"):
                if part.get(field) is not None:
                    segments.append(f"{slugify(part[field])}_mm_{field}")
        elif index is not None:
            segments = ["manual", f"entry_{index}"]
        else:
            raise ValidationError("Provide a taxonomy for this part.")
        part.update(zip(TAXONOMY, segments))

    if part.get("type_name") == "hole_cover":
        part.setdefault("oobb_type", "hole_cover")
    return part


def legacy_parts(root):
    options = load_manual_options(root / "working_manual.yaml")
    return [manual_part(option, index) for index, option in enumerate(options, start=1)]


def definition_id(part):
    if not isinstance(part, dict) or not all(isinstance(key, str) for key in part):
        raise ValidationError("Expected one YAML mapping with named fields.")
    for key, value in part.items():
        if key.startswith("taxonomy_") and key not in TAXONOMY:
            raise ValidationError(f"Unknown taxonomy field {key}.")
        if key in TAXONOMY and (not isinstance(value, str) or value != slugify(value)):
            raise ValidationError(f"{key} must be a lowercase taxonomy token. Quote numeric text.")
    if not part.get("taxonomy_1"):
        raise ValidationError("A non-empty taxonomy_1 is required.")
    if part.get("oobb"):
        raise ValidationError("Use oobb_type for CAD. The legacy oobb switch changes the output ID.")
    part_id = build_part_id(part)
    if "id" in part and part["id"] != part_id:
        raise ValidationError(f"Explicit id must match {part_id}.")
    if Path(part_id).is_reserved():
        raise ValidationError(f"{part_id} is a reserved folder name.")
    return part_id


def load_definitions(root):
    """Read all inputs before writing any generated parts."""
    legacy = legacy_parts(root)
    legacy_ids = {build_part_id(part) for part in legacy}
    parts = []
    for path in sorted((root / SOURCE).glob("*/working.yaml")):
        try:
            part = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
            part_id = definition_id(part)
            if path.parent.name != part_id:
                raise ValidationError(f"Taxonomy requires folder {part_id}.")
            if part_id in legacy_ids:
                raise ValidationError(f"{part_id} is also defined in working_manual.yaml.")
        except (ValueError, yaml.YAMLError) as exc:
            raise ValidationError(f"{path}: {exc}") from exc
        parts.append(part)
    return parts + legacy


def create_definition(root, values):
    """Reserve a new part directory before publishing a complete working.yaml."""
    part = manual_part(values)
    part_id = definition_id(part)
    if any(build_part_id(item) == part_id for item in legacy_parts(root)):
        raise ValidationError(f"{part_id} already exists in working_manual.yaml.")
    folder = root / SOURCE / part_id
    try:
        folder.mkdir(parents=True)
    except FileExistsError as exc:
        raise ValidationError(f"A folder already exists for {part_id}.") from exc
    target = folder / "working.yaml"
    write_yaml_atomically(target, part)
    return target
