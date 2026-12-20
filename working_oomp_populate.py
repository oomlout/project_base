from pathlib import Path

import working_cad
from oomp_populate_helper import build_oomp_id, write_extras
from part_details import load_definitions


def main(**kwargs):
    parts = load_definitions(Path.cwd())
    import working_oomp_populate_extra_detail
    working_oomp_populate_extra_detail.main(extras=parts)

    for part in parts:
        try:
            details = part.get("oobb_details", {})
            if not isinstance(details, dict):
                raise ValueError("oobb_details must be a mapping")
            if "oobb_type" in part or "oobb_type" in details:
                # Pass every project field through, including measurements added after intake.
                fields = {key: value for key, value in part.items() if key != "oobb_details"}
                details = {"run_scad": True, "run_solidcraft": False, **fields, **details}
                part["oobb_details"] = details
            working_cad.validate(details)
        except ValueError as exc:
            raise ValueError(f"{build_oomp_id(dict(part))}: {exc}") from exc

    write_extras(parts)


if __name__ == "__main__":
    main()
