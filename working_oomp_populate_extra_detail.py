"""Optional derived fields only. Save discovered facts, dimensions and sources
in config/part_details/<oomp-id>/working.yaml so the next build can reuse them.
"""


def main(**kwargs):
    """Projects may calculate additional fields on kwargs["extras"] here."""
