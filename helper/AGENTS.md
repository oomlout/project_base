# Helper authoring

On Windows, double-click `action_launch_documentation.bat` in the project root. The gallery is `helper/documentation.html`. Each entry shows source files and shared dependencies relative to the project root.

Run from the repository root with Python 3.10+ and PyYAML. Start with [the short index](documentation.md). Read only the relevant reference and example. Follow the project guide linked from the index. Check local dependencies in the reference.

1. Run `python action_helper.py search keyword` or `python action_helper.py explain --part ID`. Selection uses explicit `helpers`, exact IDs, matching fields, then a declared default. Ties fail. An unmatched category has no registered implementation for this record.
2. Read `helper/CATEGORY/NAME/reference.md`. Run `python action_helper.py example CATEGORY/NAME`. Inspect `working.py`, `helper.yaml` and `test_working.py` before editing.
3. Change one helper at a time. For a new helper copy `helper/_template` to a lowercase category/name folder and add an empty `__init__.py` to a new category. Replace the example, assertions, notes and metadata. Use a narrow match. No import list needs updating. A new category needs a call site in the project.
4. The folder path is the ID. Implement `action(**inputs)`. Declare every input type, units and valid bounds. Use explicit dependencies relative to the repository root for shared logic. Example YAML contains keyword arguments. Optional `preview(result)` or `preview_example(values, result)` returns an SVG. Only use approved, local previews.
5. Run `python action_helper.py examples CATEGORY/NAME`, inspect the preview and run `python action_helper.py test CATEGORY/NAME`. Record what was actually checked in notes. Never edit verification receipts or generated docs by hand.
6. Run `python action_helper.py docs CATEGORY/NAME` and `python action_helper.py docs --check`. Use `python action_helper.py docs` after renames, shared changes or matching changes. Investigate differences. Report failed tests, changed files and unverified paths.

`Verified` covers local examples and passing unit tests for the recorded inputs, code, tests, previews and declared files. It does not certify manufacturing accuracy or external installations. Use `python action_helper.py test --changed` after shared edits. The full build refreshes documentation after success. Reading or generating the documentation never runs a helper.
