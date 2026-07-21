"""Load normalized JSON documents into the canonical session contract."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from ..contracts import SessionRecord


class NormalizedSessionLoadError(ValueError):
    """Raised when a normalized session document cannot become a SessionRecord."""


class NormalizedJsonAdapter:
    """Strictly adapt normalized JSON objects into canonical session records."""

    def load_path(self, path: Path) -> SessionRecord:
        """Read UTF-8 JSON from ``path`` and validate it as one session."""

        try:
            document = path.read_text(encoding="utf-8")
        except OSError as error:
            raise NormalizedSessionLoadError(f"could not read session file: {path}") from error
        except UnicodeError as error:
            raise NormalizedSessionLoadError(f"session file must be valid UTF-8: {path}") from error
        return self.load_text(document, source_name=str(path))

    def load_directory(self, directory: Path) -> tuple[SessionRecord, ...]:
        """Load a strict one-record-per-file dataset in lexical filename order.

        Filename order makes ingestion reproducible only; canonical session
        fields remain the sole source of analytical evidence.
        """

        try:
            entries = tuple(directory.iterdir())
        except OSError as error:
            raise NormalizedSessionLoadError(
                f"could not list session directory: {directory}"
            ) from error
        if not directory.is_dir():
            raise NormalizedSessionLoadError(f"session directory does not exist: {directory}")
        non_json_entries = tuple(entry.name for entry in entries if not entry.is_file() or entry.suffix != ".json")
        if non_json_entries:
            names = ", ".join(sorted(non_json_entries))
            raise NormalizedSessionLoadError(f"session directory contains non-JSON entries: {names}")
        records = tuple(self.load_path(path) for path in sorted(entries, key=lambda path: path.name))
        session_ids = tuple(record.session_id for record in records)
        duplicates = tuple(sorted({session_id for session_id in session_ids if session_ids.count(session_id) > 1}))
        if duplicates:
            raise NormalizedSessionLoadError(
                f"session directory contains duplicate session_id values: {', '.join(duplicates)}"
            )
        return records

    def load_text(self, document: str, *, source_name: str = "input") -> SessionRecord:
        """Decode one JSON object and validate it without inference or transformation."""

        try:
            payload: Any = json.loads(document)
        except json.JSONDecodeError as error:
            raise NormalizedSessionLoadError(
                f"{source_name}: invalid JSON at line {error.lineno}, column {error.colno}"
            ) from error
        if not isinstance(payload, dict):
            raise NormalizedSessionLoadError(f"{source_name}: session document must be a JSON object")
        try:
            return SessionRecord.model_validate(payload)
        except ValidationError as error:
            raise NormalizedSessionLoadError(f"{source_name}: invalid normalized session: {error}") from error
