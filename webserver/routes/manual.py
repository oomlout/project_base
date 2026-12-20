from __future__ import annotations

from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

import part_details
from webserver.presentation import build_form_values, select_family
from webserver.services import config_form, source_writer

manual_blueprint = Blueprint("manual", __name__)


@manual_blueprint.route("/add", methods=["GET", "POST"])
def add_item():
    loaded_form_config = config_form.load_form_config(
        Path(current_app.config["CONFIG_FORM_BASE_PATH"]),
        Path(current_app.config["CONFIG_FORM_PATH"]),
    )
    current_app.config["CONFIG_FORM"] = loaded_form_config
    families = loaded_form_config["families"]
    selected_slug, family_config = select_family(
        loaded_form_config,
        request.values.get("family") if request.method == "POST" else request.args.get("family"),
    )
    if request.method == "POST":
        submitted = request.form.to_dict()
        try:
            values = source_writer.build_form_response(submitted, family_config)
            root = Path(current_app.config["REPO_ROOT"])
            target = part_details.create_definition(root, values)
        except source_writer.ValidationError as exc:
            flash(str(exc), "error")
            form_values = build_form_values(family_config, submitted)
            return render_template(
                "add_item.html",
                family_slug=selected_slug,
                family_config=family_config,
                families=families,
                form_values=form_values,
                image_viewer_enabled=False,
            )

        flash(
            f"Created {target.relative_to(root).as_posix()}. Run generation to build the part.",
            "success",
        )
        return redirect(url_for("manual.add_item", family=selected_slug))

    form_values = build_form_values(family_config)
    return render_template(
        "add_item.html",
        family_slug=selected_slug,
        family_config=family_config,
        families=families,
        form_values=form_values,
        image_viewer_enabled=False,
    )
