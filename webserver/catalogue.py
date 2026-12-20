"""Preload the catalogue without caching session or request data."""

from pathlib import Path
import secrets

from flask import current_app, render_template, request
from markupsafe import Markup

from webserver.services import file_actions, image_derivatives


def print_shortcuts():
    return [
        (code, file_actions.get_file_action(action_id).label)
        for code, action_id in file_actions.PRINT_SHORTCUTS.items()
    ]


def listing_rows(catalogue, page, parts, token=None):
    # Keep only the two default listings. Search strings and URL prefixes
    # supplied by clients must never grow the cache or change cached links.
    cacheable = parts is catalogue.sorted["name"] and not request.script_root
    cached = catalogue.rows.get(page) if cacheable else None
    if cached is None:
        slot = secrets.token_hex(32) if cacheable and page == "explore" else None
        html = Markup(render_template(
            f"components/{page}_rows.html",
            parts=parts,
            search_field_options=current_app.config["CONFIG_UI"]["search_fields"]["available"],
            print_shortcuts=print_shortcuts(),
            shortcut_design=file_actions.shortcut_design,
            token=slot or token,
        ))
        if not cacheable:
            return html
        catalogue.rows[page] = (html, slot)
    else:
        html, slot = cached
    # Markup.replace escapes the value inserted into the pre-rendered form.
    return html.replace(slot, token) if slot and token else html


def preload(app):
    cache = app.config["PARTS_CACHE"]
    catalogue = cache.catalogue()
    parts = catalogue.sorted["name"]
    with app.test_request_context("/"):
        for template in app.jinja_env.list_templates(extensions=["html"]):
            app.jinja_env.get_template(template)
        for page in ("explore", "short_names"):
            listing_rows(catalogue, page, parts)

    limit = min(cache.ASSET_LIMIT, max(0, app.config["PRELOAD_PARTS"]))
    for record in parts[:limit]:
        try:
            cache.get_part_with_assets(record["id"])
            if record["preview_file"]:
                directory = Path(record["part_dir"]).resolve()
                source = (directory / record["preview_file"]).resolve()
                if directory in source.parents:
                    settings = app.config["CONFIG_UI"]["image_serving"]
                    image_derivatives.get_served_image_path(source, settings, preset_name="explore_thumb")
                    for size in (108, 216):
                        image_derivatives.get_served_image_path(
                            source, settings, width=size, height=size,
                        )
        except OSError as exc:
            app.logger.warning("Could not preload %s: %s", record["id"], exc)
