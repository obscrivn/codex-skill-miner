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
    """Strictly adapt one normalized JSON object into a canonical session record."""

    def load_path(self, path: Path) -> SessionRecord:
        """Read UTF-8 JSON from ``path`` and validate it as one session."""

        try:
            document = path.read_text(encoding="utf-8")
        except OSError as error:
            raise NormalizedSessionLoadError(f"could not read session file: {path}") from error
        except UnicodeError as error:
            raise NormalizedSessionLoadError(f"session file must be valid UTF-8: {path}") from error
        return self.load_text(document, source_name=str(path))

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
