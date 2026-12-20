from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field
import logging
from pathlib import Path
from threading import RLock
from typing import Any

import yaml

from webserver.presentation import SORT_OPTIONS
from webserver.services import parts_repository, short_names

logger = logging.getLogger(__name__)


@dataclass
class CacheSummary:
    loaded: int = 0
    changed: int = 0
    removed: int = 0
    scanned: int = 0
    errors: list[str] = field(default_factory=list)


class Catalogue:
    """Read-only listing data shared by requests until the next change."""

    def __init__(self, records):
        self.sorted = {
            option["name"]: parts_repository.sort_parts(records, option["name"])
            for option in SORT_OPTIONS
        }
        self.navigation = parts_repository.build_taxonomy_navigation(records, {})
        self.rows = {}


class PartsCache:
    ASSET_LIMIT = 128

    def __init__(
        self,
        parts_dirs: Path | str | list[Path | str] | tuple[Path | str, ...],
        preview_priority: list[str] | None = None,
        search_field_names: list[str] | None = None,
    ):
        self.parts_dirs: list[Path] = []
        self.parts_dir = Path(".")
        self.preview_priority = list(preview_priority or [])
        self.search_field_names = list(search_field_names or ["id"])
        self._lock = RLock()
        self._records: dict[str, dict[str, Any]] = {}
        self._assets = OrderedDict()
        self._catalogue = Catalogue([])
        self._signatures: dict[str, dict[str, Any]] = {}
        self._errors: list[str] = []
        self._set_parts_dirs(parts_dirs)

    def _set_parts_dirs(
        self,
        parts_dirs: Path | str | list[Path | str] | tuple[Path | str, ...],
    ) -> None:
        if isinstance(parts_dirs, (Path, str)):
            candidates = [parts_dirs]
        else:
            candidates = list(parts_dirs or [])

        normalized: list[Path] = []
        seen: set[str] = set()
        for candidate in candidates:
            path = Path(candidate).resolve(strict=False)
            key = str(path).lower()
            if key in seen:
                continue
            seen.add(key)
            normalized.append(path)

        self.parts_dirs = normalized
        self.parts_dir = normalized[0] if normalized else Path(".")

    def set_preview_priority(self, preview_priority: list[str]) -> None:
        with self._lock:
            self.preview_priority = list(preview_priority)

    def set_parts_dirs(
        self,
        parts_dirs: Path | str | list[Path | str] | tuple[Path | str, ...],
    ) -> None:
        with self._lock:
            self._set_parts_dirs(parts_dirs)

    def set_search_field_names(self, search_field_names: list[str]) -> None:
        with self._lock:
            self.search_field_names = list(search_field_names or ["id"])

    def load_all(self) -> CacheSummary:
        with self._lock:
            logger.info("Loading parts into cache")
            records, signatures, errors = parts_repository.scan_parts(
                self.parts_dirs,
                self.preview_priority,
                self.search_field_names,
                show_progress=True,
            )
            logger.info("Loaded %s parts into cache", len(records))
            self._records = {
                key: short_names.build_short_name_entry(record)
                for key, record in records.items()
            }
            self._assets.clear()
            self._catalogue = Catalogue(list(self._records.values()))
            self._signatures = signatures
            self._errors = errors
            return CacheSummary(
                loaded=len(records),
                changed=len(records),
                removed=0,
                scanned=len(signatures),
                errors=list(errors),
            )

    def reload_changed(self) -> CacheSummary:
        with self._lock:
            changed = 0
            removed = 0
            errors = []
            current_dirs = parts_repository.list_part_directories(self.parts_dirs)
            current_ids = set(current_dirs.keys())
            known_ids = set(self._records.keys())

            for part_id, (part_dir, source_parts_dir) in current_dirs.items():
                signature = parts_repository.build_directory_signature(part_dir)
                if self._signatures.get(part_id) == signature:
                    continue
                try:
                    record = parts_repository.load_part_record(
                        part_dir,
                        source_parts_dir,
                        self.preview_priority,
                        self.search_field_names,
                    )
                except Exception as exc:
                    errors.append(f"{part_id}: {exc}")
                    continue
                if record is None:
                    current_ids.discard(part_id)
                    continue
                self._records[part_id] = short_names.build_short_name_entry(record)
                self._signatures[part_id] = record["reload_signature"]
                self._assets.pop(part_id, None)
                changed += 1

            for removed_id in sorted(known_ids - current_ids):
                self._records.pop(removed_id, None)
                self._signatures.pop(removed_id, None)
                self._assets.pop(removed_id, None)
                removed += 1

            if changed or removed:
                self._catalogue = Catalogue(list(self._records.values()))
            self._errors = errors
            return CacheSummary(
                loaded=len(self._records),
                changed=changed,
                removed=removed,
                scanned=len(current_dirs),
                errors=list(errors),
            )

    def reload_part(self, part_id: str) -> None:
        with self._lock:
            previous = self._records.get(part_id)
            if previous is None:
                return
            part_dir = Path(previous["part_dir"])
            record = parts_repository.load_part_record(
                part_dir, Path(previous["source_parts_dir"]),
                self.preview_priority, self.search_field_names,
            )
            self._assets.pop(part_id, None)
            if record is None:
                self._records.pop(part_id, None)
                self._signatures.pop(part_id, None)
            else:
                self._records[part_id] = short_names.build_short_name_entry(record)
                self._signatures[part_id] = record["reload_signature"]
            self._catalogue = Catalogue(list(self._records.values()))

    def catalogue(self) -> Catalogue:
        with self._lock:
            return self._catalogue

    def get_part_with_assets(self, part_id: str) -> dict[str, Any] | None:
        with self._lock:
            record = self._records.get(part_id)
            if record is None:
                return None
            assets = self._assets.get(part_id)
            if assets is not None:
                self._assets.move_to_end(part_id)
        if assets is None:
            # Do disk IO outside the lock. A concurrent reload supersedes this result.
            assets = parts_repository.populate_part_assets(record, self.preview_priority)
            assets["working_yaml_text"] = yaml.safe_dump(
                record["working_yaml"], allow_unicode=False, sort_keys=False,
            )
            with self._lock:
                if self._records.get(part_id) is record:
                    self._assets[part_id] = assets
                    if len(self._assets) > self.ASSET_LIMIT:
                        self._assets.popitem(last=False)
        # Detail pages add request-specific action labels to file records.
        return {**assets, "files": [dict(file) for file in assets["files"]]}

    def get_part(self, part_id: str) -> dict[str, Any] | None:
        with self._lock:
            record = self._records.get(part_id)
            if record is None:
                return None
            return dict(record)

    def get_parts(self) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(record) for record in self._records.values()]

    def get_errors(self) -> list[str]:
        with self._lock:
            return list(self._errors)
